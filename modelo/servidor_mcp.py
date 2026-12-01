"""Servidor MCP de App Meta Ads (sesión 4), a partir de la plantilla del curso.

Dos herramientas para que un asistente de IA (Claude Code, Codex, OpenCode,
Antigravity, Gemini CLI...) use tu proyecto:

    buscar_kpis_campanas   lee la vista kpis_campanas_diarios (CPA, ROAS, CTR)
    buscar_datos_diarios   lee la tabla meta_ads_inmobiliaria tal cual
    predecir_cpa_roas      lee los últimos 7 días y llama a /predict (sesión 3)

No es un servicio aparte: main.py lo monta en /mcp, dentro de tu API del modelo.
Cómo, en README.md (cinco líneas en main.py).

Protección: un token en la variable de entorno MCP_TOKEN. El asistente lo manda
en la cabecera  Authorization: Bearer <tu token>.  Sin token, /mcp responde 401.

Qué cambias tú (o tu agente): todo lo que lleva la marca CAMBIA. El resto,
déjalo como está.

Las cuatro trampas que esta plantilla ya resuelve (no las "arregles"):
  1. La librería es mcp 2.x: la clase se llama MCPServer. FastMCP era la 1.x y
     aquí da "No module named 'mcp.server.fastmcp'". Tampoco instales el paquete
     fastmcp: es otra librería.
  2. Este archivo NO se puede llamar mcp.py: taparía la librería mcp.
  3. En Render, sin RENDER_EXTERNAL_HOSTNAME en allowed_hosts, todo da
     421 Misdirected Request. Render pone esa variable solo.
  4. En main.py, el MCP se monta al final (después de tus rutas) y su gestor
     de sesiones arranca en el lifespan. Si no: /predict desaparece, o
     "Task group is not initialized".
"""
import os
import secrets
from typing import Annotated, Literal

import httpx
from mcp.server.mcpserver import MCPServer  # trampa 1: MCPServer, no FastMCP
from mcp.server.mcpserver.exceptions import ToolError
from mcp.server.transport_security import TransportSecuritySettings
from pydantic import Field
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import JSONResponse

# ======================================================================
# Tu Supabase: los mismos dos valores que web/index.html.
# ======================================================================
# La clave PUBLICABLE. Es pública por diseño: solo lee lo que la RLS deja leer a
# cualquiera (las campañas; nunca las notas de los usuarios).
# NUNCA la secreta (sb_secret_... o service_role). Si la pones, el servidor no arranca.
SUPABASE_URL = "https://zwfizseknmgbrxgjxpuc.supabase.co"
SUPABASE_KEY = "sb_publishable_Ec6l0d0ZanU6NWE8rM08GA_ezB2eUGE"

# Lo que leen las dos herramientas de búsqueda.
VISTA_KPIS = "kpis_campanas_diarios"     # vista de sql/02_vista_kpis.sql
COLUMNAS_KPIS = "fecha,campana_id,campana_nombre,evento_externo,gasto_eur,leads,cpa_eur,roas_estimado,ctr_pct"
TABLA_DIARIA = "meta_ads_inmobiliaria"   # la tabla original, tal cual
COLUMNAS_DIARIAS = ("fecha,campana_id,campana_nombre,evento_externo,importe_gastado_eur,impresiones,alcance,"
                    "clics_enlace,visitas_landing,apertura_formulario_dossier,solicitud_visita_llamada,"
                    "conversiones_leads,valor_conversion_eur")
# Para predecir hacen falta estos campos de los últimos 7 días (los de /predict).
COLUMNAS_HISTORIAL = ("fecha,evento_externo,importe_gastado_eur,impresiones,clics_enlace,"
                      "conversiones_leads,valor_conversion_eur")

CAMPANAS = Literal["CMP_INM_01", "CMP_INM_02", "CMP_INM_03", "CMP_INM_04"]
EVENTOS = Literal["Ninguno", "Fin de semana", "Jornada Puertas Abiertas", "Fatiga creativa"]
DESCRIPCION_CAMPANAS = (
    "CMP_INM_01 = Captación compradores obra nueva, CMP_INM_02 = Captación propietarios (valoración), "
    "CMP_INM_03 = Remarketing dossier y visitas, CMP_INM_04 = Promoción viviendas de lujo en la costa"
)

# La API de tu modelo. Por defecto, la de este mismo servicio: en local escucha
# en el puerto 8000 y en Render en $PORT. Solo si tu modelo está en otra URL,
# pon esa URL en la variable de entorno URL_MODELO.
URL_MODELO = os.environ.get("URL_MODELO") or f"http://127.0.0.1:{os.environ.get('PORT', '8000')}"

mcp = MCPServer(
    name="app-meta-ads",
    instructions=(
        "Datos SIMULADOS de 4 campañas de Meta Ads de una inmobiliaria, una fila por campaña y día, "
        "del 2026-08-28 al 2026-11-25 (360 filas). " + DESCRIPCION_CAMPANAS + ". "
        "Usa buscar_kpis_campanas para preguntas sobre CPA, ROAS estimado o CTR (ya calculados); "
        "buscar_datos_diarios para el detalle del embudo (impresiones, clics, visitas, formularios, llamadas) "
        "o para filtrar por gasto; y predecir_cpa_roas para el CPA y el ROAS estimado de mañana. "
        "El ROAS es estimado: el valor de conversión no son ingresos reales. "
        "No inventes cifras: sácalas de las herramientas y di de cuál sale cada una."
    ),
)


# ---------- Ayudantes (no son herramientas: la IA no los ve) ----------

def _clave_secreta(clave: str) -> bool:
    """True si la clave de Supabase es secreta (sb_secret_ o una service_role antigua)."""
    if clave.startswith("sb_secret_"):
        return True
    if clave.startswith("eyJ"):  # las claves antiguas son un JWT: el rol va dentro
        import base64, json
        try:
            cuerpo = clave.split(".")[1]
            datos = json.loads(base64.urlsafe_b64decode(cuerpo + "=" * (-len(cuerpo) % 4)))
            return datos.get("role") == "service_role"
        except Exception:
            return False
    return False


if _clave_secreta(SUPABASE_KEY):
    raise RuntimeError(
        "SUPABASE_KEY es una clave SECRETA. El MCP solo puede usar la publicable "
        "(sb_publishable_... o anon). Cámbiala, y si ya la subiste a GitHub, "
        "genera otra en Supabase (Project Settings, API Keys)."
    )


def _numero(valor: float) -> str:
    """400000.0 se escribe 400000: una columna de enteros de Supabase no acepta el '.0'."""
    return str(int(valor)) if float(valor).is_integer() else str(valor)


def _leer_supabase(tabla: str, filtros: list[tuple[str, str]]) -> httpx.Response:
    """Lee una tabla o vista por la API REST de Supabase y pide el total de filas que cumplen."""
    cabeceras = {"apikey": SUPABASE_KEY, "Prefer": "count=exact"}
    try:
        respuesta = httpx.get(f"{SUPABASE_URL}/rest/v1/{tabla}", params=filtros, headers=cabeceras, timeout=20)
    except httpx.HTTPError as error:
        raise ToolError(f"No he podido conectar con Supabase ({error}). Prueba otra vez en un momento.")
    if respuesta.status_code not in (200, 206):  # 206: "te doy una parte de las filas", también vale
        raise ToolError(f"Supabase ha dado un error {respuesta.status_code}: {respuesta.text[:300]}")
    return respuesta


def _resultado(respuesta: httpx.Response) -> dict:
    filas = respuesta.json()
    total = int(respuesta.headers.get("content-range", "*/0").split("/")[-1])  # "0-9/245" quiere decir 245
    resultado = {"encontradas": total, "mostradas": len(filas), "filas": filas}
    if total == 0:
        resultado["aviso"] = "Ninguna fila cumple. Prueba con menos filtros (por ejemplo, sin evento o sin fechas)."
    return resultado


def _filtros_comunes(campana, evento, desde, hasta) -> list[tuple[str, str]]:
    filtros = []
    if campana:
        # Vale el código (CMP_INM_04) o una palabra del nombre (lujo, remarketing...).
        palabra = "".join(c for c in campana.strip().replace(" ", "_") if c.isalnum() or c == "_")
        filtros.append(("or", f"(campana_id.ilike.*{palabra}*,campana_nombre.ilike.*{palabra}*)"))
    if evento:
        filtros.append(("evento_externo", f"eq.{evento}"))
    if desde:
        filtros.append(("fecha", f"gte.{desde}"))
    if hasta:
        filtros.append(("fecha", f"lte.{hasta}"))
    return filtros


# Descripciones de los parámetros que comparten las dos búsquedas.
CampanaTexto = Annotated[str | None, Field(
    description="Campaña: su código (CMP_INM_01 a CMP_INM_04) o una palabra de su nombre, "
                "por ejemplo 'remarketing', 'lujo', 'propietarios' u 'obra'. Vacío = todas.")]
EventoFiltro = Annotated[EVENTOS | None, Field(description="Solo los días con este evento externo. Vacío = todos.")]
Desde = Annotated[str | None, Field(description="Primera fecha, AAAA-MM-DD (los datos van de 2026-08-28 a 2026-11-25)",
                                    pattern=r"^\d{4}-\d{2}-\d{2}$")]
Hasta = Annotated[str | None, Field(description="Última fecha, AAAA-MM-DD", pattern=r"^\d{4}-\d{2}-\d{2}$")]
Orden = Annotated[Literal["de_menor_a_mayor", "de_mayor_a_menor"], Field(description="Sentido del orden")]
Limite = Annotated[int, Field(description="Cuántas filas devolver como mucho", ge=1, le=20)]


# ---------- Las tres herramientas ----------
# La IA no lee tu código: lee el nombre de la herramienta, su docstring y la
# descripción de cada parámetro. Eso es la interfaz.

@mcp.tool()
def buscar_kpis_campanas(
    campana: CampanaTexto = None,
    evento: EventoFiltro = None,
    cpa_minimo: Annotated[float | None, Field(description="CPA mínimo en €/lead (el CPA diario va de 1,69 a 29,29)", ge=0)] = None,
    cpa_maximo: Annotated[float | None, Field(description="CPA máximo en €/lead", ge=0)] = None,
    desde: Desde = None,
    hasta: Hasta = None,
    ordenar_por: Annotated[Literal["cpa_eur", "roas_estimado", "ctr_pct", "fecha"],
                           Field(description="Columna por la que ordenar")] = "cpa_eur",
    orden: Orden = "de_mayor_a_menor",
    limite: Limite = 10,
) -> dict:
    """Busca días de campaña con sus KPIs ya calculados: CPA (€/lead), ROAS estimado y CTR (%).

    Úsala para preguntas como "¿qué días tuvo peor CPA la campaña de lujo?" o "¿qué tal fue el
    remarketing en las Jornadas de Puertas Abiertas?". Devuelve cuántas filas cumplen en total y
    las primeras: fecha, campaña, evento, gasto, leads, CPA, ROAS estimado y CTR.
    """
    filtros = [
        ("select", COLUMNAS_KPIS),
        ("order", f"{ordenar_por}.{'asc' if orden == 'de_menor_a_mayor' else 'desc'}"),
        ("limit", str(limite)),
        *_filtros_comunes(campana, evento, desde, hasta),
    ]
    if cpa_minimo is not None:
        filtros.append(("cpa_eur", f"gte.{_numero(cpa_minimo)}"))
    if cpa_maximo is not None:
        filtros.append(("cpa_eur", f"lte.{_numero(cpa_maximo)}"))
    return _resultado(_leer_supabase(VISTA_KPIS, filtros))


@mcp.tool()
def buscar_datos_diarios(
    campana: CampanaTexto = None,
    evento: EventoFiltro = None,
    gasto_minimo: Annotated[float | None, Field(description="Gasto mínimo del día en euros (el gasto diario va de 27,10 a 128,08 €)", ge=0)] = None,
    gasto_maximo: Annotated[float | None, Field(description="Gasto máximo del día en euros", ge=0)] = None,
    desde: Desde = None,
    hasta: Hasta = None,
    orden: Orden = "de_mayor_a_menor",
    limite: Limite = 10,
) -> dict:
    """Busca filas de la tabla original de campañas, tal cual, ordenadas por gasto del día.

    Úsala para el detalle del embudo (impresiones, alcance, clics, visitas a la landing, aperturas
    del formulario del dossier, solicitudes de visita o llamada, leads y valor de conversión en €)
    o para filtrar por gasto. No trae CPA ni ROAS calculados: para eso, buscar_kpis_campanas.
    """
    filtros = [
        ("select", COLUMNAS_DIARIAS),
        ("order", f"importe_gastado_eur.{'asc' if orden == 'de_menor_a_mayor' else 'desc'}"),
        ("limit", str(limite)),
        *_filtros_comunes(campana, evento, desde, hasta),
    ]
    if gasto_minimo is not None:
        filtros.append(("importe_gastado_eur", f"gte.{_numero(gasto_minimo)}"))
    if gasto_maximo is not None:
        filtros.append(("importe_gastado_eur", f"lte.{_numero(gasto_maximo)}"))
    return _resultado(_leer_supabase(TABLA_DIARIA, filtros))


@mcp.tool()
def predecir_cpa_roas(
    campana_id: Annotated[CAMPANAS, Field(description="Código de la campaña. " + DESCRIPCION_CAMPANAS)],
    evento_manana: Annotated[EVENTOS, Field(
        description="Evento previsto para el día que se predice: 'Ninguno', 'Fin de semana' (sábado o "
                    "domingo), 'Jornada Puertas Abiertas' o 'Fatiga creativa' (el anuncio lleva tiempo y cansa)")] = "Ninguno",
) -> dict:
    """Predice el CPA (€/lead) y el ROAS estimado del día siguiente al último dato de una campaña.

    El modelo usa los últimos 7 días de esa campaña (los lee esta herramienta) y el evento previsto.
    Se equivoca de media ±1,16 €/lead en el CPA y ±1,19 en el ROAS (examen con los últimos 18 días).
    Devuelve también las medias de la última semana para comparar. Datos simulados: es orientativo.
    """
    historial = _leer_supabase(TABLA_DIARIA, [
        ("select", COLUMNAS_HISTORIAL),
        ("campana_id", f"eq.{campana_id}"),
        ("order", "fecha.desc"),
        ("limit", "7"),
    ]).json()
    if len(historial) < 7:
        raise ToolError(f"Solo hay {len(historial)} días de {campana_id}: hacen falta 7.")
    entrada = {"campana_id": campana_id, "evento_manana": evento_manana, "historial": historial[::-1]}
    try:
        respuesta = httpx.post(f"{URL_MODELO}/predict", json=entrada, timeout=90)  # Render gratis tarda en despertar
    except httpx.HTTPError:
        raise ToolError("La API del modelo no responde. Si está en Render gratis, puede estar despertando: prueba otra vez en un minuto.")
    if respuesta.status_code == 422:
        raise ToolError(f"El modelo no acepta estos datos: {respuesta.json().get('detail')}")
    if respuesta.status_code != 200:
        raise ToolError(f"La API del modelo ha dado un error {respuesta.status_code}. Prueba otra vez en un momento.")
    return {
        "entrada": {"campana_id": campana_id, "evento_manana": evento_manana,
                    "historial_desde": historial[-1]["fecha"], "historial_hasta": historial[0]["fecha"]},
        "prediccion": respuesta.json(),
        "aviso": "CPA en €/lead y ROAS estimado (valor de conversión estimado / gasto). Datos simulados: orientativo.",
    }


# ---------- El token y la aplicación web del MCP (no hace falta tocar nada) ----------

def error_de_token(cabecera: str | None) -> str | None:
    """Devuelve un mensaje si falta el token o no es el bueno; None si todo está bien."""
    token = os.environ.get("MCP_TOKEN", "")
    if not token:
        return "El servidor no tiene token: falta la variable de entorno MCP_TOKEN."
    if not cabecera:
        return "Falta el token. Manda la cabecera  Authorization: Bearer <tu token>."
    if not secrets.compare_digest(cabecera.encode(), f"Bearer {token}".encode()):
        return "El token no es correcto. Revisa la cabecera Authorization en la configuración de tu asistente."
    return None


class PideToken(BaseHTTPMiddleware):
    """Solo /mcp pide token: /health, /info y /predict siguen abiertos para tu web."""

    async def dispatch(self, request, call_next):
        if request.url.path.startswith("/mcp"):
            error = error_de_token(request.headers.get("authorization"))
            if error:
                return JSONResponse(status_code=401, content={"error": error})
        return await call_next(request)


app_mcp = mcp.streamable_http_app(
    stateless_http=True,  # sin sesiones en memoria: Render gratis se duerme y las perdería
    json_response=True,   # respuestas JSON normales, sin streaming
    # Trampa 3: qué nombres de servidor se aceptan. Tu ordenador y tu URL de Render
    # (Render pone RENDER_EXTERNAL_HOSTNAME solo). Sin esto, en Render: 421.
    transport_security=TransportSecuritySettings(
        allowed_hosts=["localhost:*", "127.0.0.1:*", os.environ.get("RENDER_EXTERNAL_HOSTNAME", "localhost")],
    ),
)
app_mcp.add_middleware(PideToken)
