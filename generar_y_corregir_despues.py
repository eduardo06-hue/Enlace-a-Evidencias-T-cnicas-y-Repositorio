#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Correcciones conservadoras y reanalisis Bandit para los repositorios de Despues.

- Solo trabaja sobre la carpeta Despues situada junto a este script.
- Crea una copia de seguridad externa antes de modificar cada archivo.
- No modifica los reportes originales reporte_banditN.json.
- Aplica unicamente transformaciones textuales muy concretas.
- Genera reporte_bandit_corregido.json por repositorio y un informe_comparativo.json.
- Los hallazgos que requieren criterio humano quedan documentados como pendientes.
"""

from pathlib import Path
import json
import re
import shutil
import subprocess
import sys
from datetime import datetime

BASE = Path(__file__).resolve().parent
DESPUES = BASE / "Despues"
RESPALDO = BASE / "Despues_respaldo"
REPORTE_FINAL = "reporte_bandit_corregido.json"
VERSION_ESPERADA = "1.9.4"

# Cambios concretos que no dependen de adivinar la intencion del programa.
def aplicar_correcciones(texto, ruta_relativa):
    cambios = []

    # Flask: evitar el depurador interactivo en ejecuciones normales.
    nuevo, n = re.subn(
        r'(\.run\s*\([^()\n]*?\bdebug\s*=\s*)True\b',
        r'\1False',
        texto
    )
    if n:
        texto = nuevo
        cambios.append({
            "regla": "B201",
            "cantidad": n,
            "detalle": "Se cambio debug=True por debug=False en llamadas app.run."
        })

    # Requests: volver a validar certificados TLS/SSL.
    # Solo elimina el argumento literal verify=False; no toca otras opciones.
    nuevo, n = re.subn(r'\bverify\s*=\s*False\s*,\s*', '', texto)
    if n:
        texto = nuevo
        cambios.append({
            "regla": "B501",
            "cantidad": n,
            "detalle": "Se elimino verify=False para restablecer la validacion de certificados."
        })
    nuevo, n = re.subn(r',\s*\bverify\s*=\s*False\b', '', texto)
    if n:
        texto = nuevo
        cambios.append({
            "regla": "B501",
            "cantidad": n,
            "detalle": "Se elimino verify=False para restablecer la validacion de certificados."
        })

    # Caso especifico del repositorio de ejercicios:
    # test proviene de una tupla fija de nombres de metodos, por lo que getattr es adecuado.
    nuevo, n = re.subn(
        r'eval\(\s*["\']c\.[ "\']?\s*\+\s*test\s*\+\s*["\']\(\)["\']\s*\)',
        'getattr(c, test)()',
        texto
    )
    if n:
        texto = nuevo
        cambios.append({
            "regla": "B307",
            "cantidad": n,
            "detalle": "Se sustituyo el patron eval de nombres de metodo fijos por getattr."
        })

    # Limpieza de consola: sustituir comandos cls/clear invocados con shell.
    # Se limita a las formas exactas observadas en estos repositorios.
    patrones_limpieza = [
        (r'os\.system\(\s*[\'"]cls[\'"]\s*if\s*os\.name\s*==\s*[\'"]nt[\'"]\s*else\s*[\'"]clear[\'"]\s*\)',
         'print("\\033[2J\\033[H", end="")'),
        (r'os\.system\(\s*command\s*\)',
         'print("\\033[2J\\033[H", end="")'),
        (r'subprocess\.run\(\s*command\s*,\s*shell\s*=\s*True\s*\)',
         'print("\\033[2J\\033[H", end="")'),
    ]
    for patron, reemplazo in patrones_limpieza:
        nuevo, n = re.subn(patron, reemplazo, texto)
        if n:
            texto = nuevo
            cambios.append({
                "regla": "B605/B602",
                "cantidad": n,
                "detalle": "Se sustituyo el comando de limpieza de consola por secuencias ANSI."
            })

    # El comando fijo de Windows para cambiar dimensiones no es esencial para el juego.
    nuevo, n = re.subn(
        r'^\s*os\.system\(\s*[\'"]mode con lines=\d+ cols=\d+[\'"]\s*\)\s*$',
        '# Se omite el ajuste opcional del tamano de la consola.',
        texto,
        flags=re.MULTILINE
    )
    if n:
        texto = nuevo
        cambios.append({
            "regla": "B605/B607",
            "cantidad": n,
            "detalle": "Se retiro el ajuste opcional del tamano de la consola."
        })

    return texto, cambios


def leer_json(ruta):
    try:
        return json.loads(ruta.read_text(encoding="utf-8-sig"))
    except Exception:
        return {}


def resumen_bandit(datos):
    resultados = datos.get("results", []) or []
    metricas = datos.get("metrics", {}).get("_totals", {})
    # Usar resultados como fuente del total; las severidades se cuentan individualmente.
    high = sum(1 for x in resultados if x.get("issue_severity") == "HIGH")
    medium = sum(1 for x in resultados if x.get("issue_severity") == "MEDIUM")
    low = sum(1 for x in resultados if x.get("issue_severity") == "LOW")
    loc = metricas.get("loc", 0)
    return {
        "high": high,
        "medium": medium,
        "low": low,
        "total": len(resultados),
        "loc": loc,
        "densidad_por_1000_loc": round(len(resultados) * 1000 / loc, 2) if loc else None,
        "errores_analisis": datos.get("errors", []) or []
    }


def clasificar_pendiente(h):
    regla = h.get("test_id", "")
    recomendaciones = {
        "B105": "Revisar credenciales o secretos incrustados; moverlos a variables de entorno/configuracion segura.",
        "B106": "Revisar credenciales de base de datos; no sustituirlas automaticamente sin configurar el entorno.",
        "B608": "Reescribir la consulta SQL con parametros preparados (%s y tupla de valores en mysql.connector).",
        "B507": "Configurar verificacion de claves SSH conocidas; reemplazar AutoAddPolicy solo despues de registrar la clave legitima.",
        "B601": "Revisar el comando remoto y validar/evitar concatenacion de datos externos.",
        "B110": "Revisar la excepcion y registrar o manejar el error; no dejar pass sin justificacion.",
        "B113": "Agregar timeout apropiado a la solicitud HTTP y probar el comportamiento ante demora.",
        "B310": "Validar que la URL use esquema HTTPS/HTTP permitido y que los parametros no permitan esquemas inesperados.",
        "B311": "Conservar si es aleatoriedad no criptografica; usar secrets solo si el valor protege acceso o informacion.",
        "B314": "Usar defusedxml.ElementTree para analizar XML no confiable y comprobar la dependencia.",
        "B405": "Usar defusedxml en lugar de xml.etree.ElementTree cuando se procese XML no confiable.",
        "B404": "Revisar si subprocess es necesario; el aviso por importacion no implica por si solo una vulnerabilidad.",
        "B602": "Evitar shell=True; pasar el ejecutable y sus argumentos como lista si se necesita subprocess.",
        "B605": "Evitar comandos de shell; usar una API de Python o argumentos controlados.",
        "B607": "Usar rutas/ejecutables controlados o evitar la invocacion del comando.",
        "B501": "Restablecer la validacion TLS; si hay certificados internos, configurar una CA confiable.",
        "B201": "Desactivar el modo debug en despliegues; verificar que la aplicacion siga iniciando.",
        "B307": "Evitar eval; usar ast.literal_eval o una alternativa especifica como getattr cuando corresponda."
    }
    return recomendaciones.get(regla, "Revisar manualmente el contexto y decidir una correccion segura.")


def main():
    if not DESPUES.is_dir():
        print(f"ERROR: No se encontro la carpeta: {DESPUES}")
        print("Coloca este script en la misma carpeta que Despues.")
        return 1

    try:
        import bandit
        from bandit.core import __version__ as bandit_version
    except Exception:
        bandit_version = "desconocida"

    print(f"Bandit instalado: {bandit_version}")
    print(f"Carpeta analizada: {DESPUES}")
    repositorios = sorted(p for p in DESPUES.iterdir() if p.is_dir())
    print(f"Repositorios encontrados: {len(repositorios)}")

    RESPALDO.mkdir(exist_ok=True)
    informe = {
        "fecha": datetime.now().isoformat(timespec="seconds"),
        "bandit_version": bandit_version,
        "nota": "Solo se aplican correcciones conservadoras. Los casos restantes requieren revision manual.",
        "repositorios": {}
    }

    for repo in repositorios:
        print(f"\nAnalizando: {repo.name}")
        cambios_repo = []
        respaldo_repo = RESPALDO / repo.name

        # No analizar ni modificar carpetas de respaldo ni entornos virtuales.
        excluir_partes = {".venv", "venv", "__pycache__", ".git", "site-packages"}
        archivos = [
            f for f in repo.rglob("*.py")
            if not any(parte in excluir_partes for parte in f.parts)
            and RESPALDO not in f.parents
        ]

        for archivo in archivos:
            try:
                original = archivo.read_text(encoding="utf-8-sig")
            except UnicodeDecodeError:
                try:
                    original = archivo.read_text(encoding="cp1252")
                except Exception:
                    continue

            corregido, cambios = aplicar_correcciones(original, archivo.relative_to(repo).as_posix())
            if corregido != original:
                destino_respaldo = respaldo_repo / archivo.relative_to(repo)
                destino_respaldo.parent.mkdir(parents=True, exist_ok=True)
                if not destino_respaldo.exists():
                    shutil.copy2(archivo, destino_respaldo)
                archivo.write_text(corregido, encoding="utf-8")
                for cambio in cambios:
                    cambio["archivo"] = archivo.relative_to(repo).as_posix()
                    cambios_repo.append(cambio)

        # Buscar reporte previo original, sin usar el reporte corregido como linea base.
        reportes_base = sorted(
            f for f in repo.glob("reporte_bandit*.json")
            if f.name != REPORTE_FINAL
        )
        datos_base = leer_json(reportes_base[0]) if reportes_base else {}
        resumen_antes = resumen_bandit(datos_base) if datos_base else None

        reporte_salida = repo / REPORTE_FINAL
        comando = [
            sys.executable, "-m", "bandit",
            "-r", ".", "-f", "json", "-q",
            "-o", str(reporte_salida)
        ]
        resultado = subprocess.run(
            comando, cwd=repo, capture_output=True, text=True, encoding="utf-8", errors="replace"
        )

        datos_despues = leer_json(reporte_salida)
        if not datos_despues:
            print("ERROR: Bandit no produjo un JSON legible.")
            print((resultado.stderr or resultado.stdout)[-1500:])
            continue

        resumen_despues = resumen_bandit(datos_despues)
        pendientes = []
        for h in datos_despues.get("results", []) or []:
            pendientes.append({
                "regla": h.get("test_id"),
                "severidad": h.get("issue_severity"),
                "confianza": h.get("issue_confidence"),
                "archivo": h.get("filename"),
                "linea": h.get("line_number"),
                "descripcion": h.get("issue_text"),
                "accion_sugerida": clasificar_pendiente(h)
            })

        mejora = None
        if resumen_antes and resumen_antes["total"]:
            mejora = round(
                (resumen_antes["total"] - resumen_despues["total"])
                / resumen_antes["total"] * 100, 2
            )

        informe["repositorios"][repo.name] = {
            "reporte_base": reportes_base[0].name if reportes_base else None,
            "correcciones_automaticas": cambios_repo,
            "antes": resumen_antes,
            "despues": resumen_despues,
            "variacion_porcentual_hallazgos": mejora,
            "hallazgos_pendientes": pendientes
        }

        print(f"Correcciones automaticas aplicadas: {len(cambios_repo)}")
        print(
            f"Hallazgos despues: {resumen_despues['total']} "
            f"(High {resumen_despues['high']}, Medium {resumen_despues['medium']}, "
            f"Low {resumen_despues['low']})"
        )
        print(f"Reporte: {reporte_salida.name}")
        if resumen_despues["errores_analisis"]:
            print(f"ADVERTENCIA: {len(resumen_despues['errores_analisis'])} error(es) de analisis.")

    ruta_informe = BASE / "informe_comparativo.json"
    ruta_informe.write_text(
        json.dumps(informe, indent=4, ensure_ascii=False),
        encoding="utf-8"
    )
    print("\nProceso finalizado.")
    print(f"Informe comparativo: {ruta_informe}")
    print(f"Copias de seguridad: {RESPALDO}")
    print("IMPORTANTE: revisa los hallazgos pendientes antes de afirmar que los proyectos son seguros.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
