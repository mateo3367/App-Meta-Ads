// bot-mcp (sesión 6, escalón 5 "Tu bot conversa"): mi bot de Telegram contesta preguntas sobre mis
// campañas con los datos de mi MCP. Telegram llama a esta función cada vez que escribo al bot
// (webhook). Mi pregunta es la tarea del modo agente: Gemini pide herramientas a mi MCP, en un bucle
// con límite de vueltas, y escribe la respuesta.
//
// El cliente MCP, Gemini con modelos de reserva, Telegram, despertarMcp y enOrden son los de
// agente-mcp (plantilla del curso), copiados sin cambios.
//
// Secretos (panel de Supabase, Edge Functions, Secrets). Ninguna clave va en este archivo.
//   Los de agente-mcp: TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID, MCP_URL, MCP_TOKEN, GEMINI_API_KEY y
//   GEMINI_MODEL. Y uno nuevo: TELEGRAM_WEBHOOK_SECRET, el secret_token que se pone en setWebhook.
// Se despliega SIN verificación de JWT: la puerta es la cabecera X-Telegram-Bot-Api-Secret-Token.
// Conversa con cualquier chat privado (el botón de la web lleva a él) y contesta a quien pregunta.
// A grupos y canales, nada. Datos simulados y herramientas de solo lectura (decisiones.md, 03/12/2026).

type Fila = Record<string, any>;

const NOMBRE = "App Meta Ads";
const APP = "https://app-meta-ads-sigma.vercel.app";

const CONTEXTO = "Eres el asistente de App Meta Ads y hablas por Telegram con quien pregunte por las campañas de una " +
  "inmobiliaria. Los datos son simulados: 4 campañas de Meta Ads, un día por fila, del 28/08/2026 al 25/11/2026. " +
  "CMP_INM_01 = Captación compradores obra nueva, CMP_INM_02 = Captación propietarios (valoración), " +
  "CMP_INM_03 = Remarketing dossier y visitas, CMP_INM_04 = Promoción viviendas de lujo en la costa. " +
  "El CPA va en euros por lead (escribe \"€ por lead\", nunca \"€/lead\") y el ROAS es estimado: el valor de " +
  "conversión no son ingresos reales. Para el CPA y el ROAS de mañana, usa predecir_cpa_roas; su error medio es " +
  "±1,16 € por lead en CPA y ±1,19 en ROAS. Si la pregunta no va de las campañas, dilo en una frase y explica qué " +
  "puedes contestar.";

const BIENVENIDA = "Hola. Pregúntame por las 4 campañas de Meta Ads, por ejemplo:\n" +
  "- ¿Qué días tuvo peor CPA la campaña de lujo?\n" +
  "- ¿Qué tal fue el remarketing en las Jornadas de Puertas Abiertas?\n" +
  "- ¿Cómo irá mañana la campaña de obra nueva si hay fatiga creativa?\n" +
  "Contesto con los datos de mi MCP. Datos simulados.";

const MAX_VUELTAS = 6; // cuántas veces, como mucho, se le pregunta a Gemini por mensaje
const MAX_LLAMADAS = 10; // cuántas herramientas, como mucho, puede pedir por mensaje
const MAX_SEGUNDOS = 110; // para antes de los 150 segundos que da Supabase a una función
const MODELO_POR_DEFECTO = "gemini-3.5-flash-lite";
const MODELOS_DE_RESERVA = ["gemini-2.5-flash", "gemini-flash-lite-latest"]; // si el tuyo da 503 o 429

declare const EdgeRuntime: { waitUntil(promesa: Promise<unknown>): void };

const env = (nombre: string) => Deno.env.get(nombre) ?? "";

// Un error, en una línea y sin ningún secreto dentro (algunos errores de red llevan la URL).
function limpio(e: unknown): string {
  let texto = String(e).replace(/^Error: /, "");
  for (const secreto of [env("TELEGRAM_BOT_TOKEN"), env("MCP_TOKEN"), env("GEMINI_API_KEY"), env("AGENTE_TOKEN")]) {
    if (secreto) texto = texto.replaceAll(secreto, "***");
  }
  return texto.slice(0, 300);
}

function respuesta(datos: unknown, estado = 200) {
  return new Response(JSON.stringify(datos, null, 2) + "\n", {
    status: estado,
    headers: { "Content-Type": "application/json; charset=utf-8" },
  });
}

const hoy = () =>
  new Intl.DateTimeFormat("es-ES", { timeZone: "Europe/Madrid", weekday: "long", day: "numeric", month: "numeric" })
    .format(new Date());

// ---------- El cliente MCP: unas 40 líneas, sin librerías ----------
// MCP por HTTP es JSON-RPC: un POST con {"jsonrpc": "2.0", "id": 1, "method": ..., "params": ...}.
// Tu servidor de la S4 (stateless_http=True) no necesita saludo: ni initialize ni
// Mcp-Session-Id. Se le pide lo que sea directamente. Contesta en JSON o, si no tiene
// json_response=True, en SSE ("event: message" y "data: {...}"): este cliente entiende las dos.
let idMcp = 0;
const PISTAS: Record<number, string> = {
  401: "MCP_TOKEN no es el token de tu servidor",
  404: "¿MCP_URL acaba en /mcp?",
  421: "el servidor no acepta este nombre: revisa allowed_hosts",
};

async function mcp(metodo: string, params: Fila = {}): Promise<Fila> {
  const id = ++idMcp;
  let r: Response;
  try {
    r = await fetch(env("MCP_URL"), {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        Accept: "application/json, text/event-stream", // el MCP pide que aceptes las dos
        Authorization: `Bearer ${env("MCP_TOKEN")}`,
      },
      body: JSON.stringify({ jsonrpc: "2.0", id, method: metodo, params }),
      signal: AbortSignal.timeout(90_000), // Render gratis tarda casi un minuto en despertar
    });
  } catch (e) {
    throw new Error(`Tu MCP no responde (${limpio(e)})`);
  }
  const texto = await r.text();
  if (!r.ok) throw new Error(`Tu MCP respondió ${r.status} (${PISTAS[r.status] ?? texto.slice(0, 150)})`);
  let mensajes: Fila[];
  try {
    mensajes = (r.headers.get("content-type") ?? "").includes("text/event-stream")
      ? texto.split(/\r?\n/).filter((l) => l.startsWith("data:")).map((l) => JSON.parse(l.slice(5)))
      : [JSON.parse(texto)];
  } catch {
    throw new Error(`Tu MCP no ha contestado en JSON: ${texto.slice(0, 120)}`);
  }
  const m = mensajes.find((x) => x.id === id);
  if (!m) throw new Error(`Tu MCP no ha contestado a ${metodo}`);
  if (m.error) throw new Error(`Tu MCP dice: ${m.error.message}`);
  return m.result;
}

const listarHerramientas = async (): Promise<Fila[]> => (await mcp("tools/list")).tools ?? [];

// Llama a una herramienta y devuelve su respuesta ya leída: JSON si lo es; si no, el texto.
// Apunta su nombre en "usadas": de ahí sale la línea de Logs.
async function llamarHerramienta(nombre: string, argumentos: Fila, usadas: string[]): Promise<any> {
  usadas.push(nombre);
  const r = await mcp("tools/call", { name: nombre, arguments: argumentos });
  const texto = (r.content ?? []).map((c: Fila) => c.text ?? "").join("");
  if (r.isError) throw new Error(`${nombre} dio error: ${texto.slice(0, 300)}`);
  try {
    return JSON.parse(texto);
  } catch {
    return r.structuredContent ?? texto;
  }
}

// ---------- Gemini, con modelos de reserva ----------
// Si el modelo pedido da 503 (saturado), 429 (cuota) o 404 (no existe), prueba el siguiente.
// Devuelve también qué modelo ha contestado: es el que sale en Logs.
async function gemini(cuerpo: Fila, preferido = ""): Promise<Fila> {
  if (!env("GEMINI_API_KEY")) throw new Error("falta el secreto GEMINI_API_KEY");
  const modelos = [...new Set([preferido || env("GEMINI_MODEL") || MODELO_POR_DEFECTO, ...MODELOS_DE_RESERVA])];
  const fallos: string[] = [];
  for (const modelo of modelos) {
    let r: Response;
    try {
      r = await fetch(`https://generativelanguage.googleapis.com/v1beta/models/${modelo}:generateContent`, {
        method: "POST",
        headers: { "Content-Type": "application/json", "x-goog-api-key": env("GEMINI_API_KEY") },
        body: JSON.stringify(cuerpo),
        signal: AbortSignal.timeout(40_000),
      });
    } catch {
      fallos.push(`${modelo}: sin respuesta`);
      continue;
    }
    if (r.ok) return { ...(await r.json()), modelo };
    const motivo = (await r.json().catch(() => ({})))?.error?.message ?? ""; // "API key not valid", por ejemplo
    fallos.push(`${modelo}: ${r.status} ${String(motivo).slice(0, 100)}`.trim());
    if (![404, 429, 500, 503].includes(r.status)) break; // otro error no se arregla cambiando de modelo
  }
  throw new Error(`Gemini no responde (${fallos.join(", ")})`);
}

const textoDe = (contenido: Fila) =>
  (contenido?.parts ?? []).map((p: Fila) => p.text ?? "").join("").trim()
    .replace(/\*\*/g, "").replace(/^#+\s*/gm, ""); // por si se le escapa algo de Markdown

function paraGemini(esquema: Fila = {}): Fila {
  const base = esquema.anyOf?.find((x: Fila) => x.type !== "null") ?? esquema;
  const s: Fila = {};
  for (const k of ["type", "description", "enum", "required"]) if (base[k] ?? esquema[k]) s[k] = base[k] ?? esquema[k];
  if (base.items) s.items = paraGemini(base.items);
  if (base.properties) {
    s.properties = Object.fromEntries(Object.entries(base.properties).map(([k, v]) => [k, paraGemini(v as Fila)]));
  }
  return s;
}

async function enviarTelegram(texto: string, chatId: string) {
  let r: Response;
  try {
    r = await fetch(`https://api.telegram.org/bot${env("TELEGRAM_BOT_TOKEN")}/sendMessage`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        chat_id: chatId,
        text: texto.slice(0, 4000), // Telegram corta en 4096 caracteres
        link_preview_options: { is_disabled: true },
      }), // texto plano: sin parse_mode, un asterisco no rompe nada
      signal: AbortSignal.timeout(20_000),
    });
  } catch (e) {
    throw new Error(`Telegram no responde (${limpio(e)})`);
  }
  const d = await r.json().catch(() => ({}));
  if (!r.ok || !d.ok) throw new Error(`Telegram respondió ${r.status}: ${d.description ?? "sin detalle"}`);
}

// Render gratis se duerme: antes de nada, se despierta el servicio de tu MCP (su /health).
async function despertarMcp(): Promise<number> {
  const inicio = Date.now();
  try {
    const r = await fetch(new URL("/health", env("MCP_URL")), { signal: AbortSignal.timeout(90_000) });
    await r.body?.cancel();
  } catch { /* si no hay /health, ya lo dirá la primera llamada al MCP */ }
  return Math.round((Date.now() - inicio) / 1000);
}

// ["buscar_X", "predecir_Y", "predecir_Y"] se escribe ["buscar_X", "predecir_Y x2"].
function enOrden(usadas: string[]): string[] {
  const salida: string[] = [];
  for (const n of usadas) {
    const ultima = salida.at(-1) ?? "";
    if (ultima === n || ultima.startsWith(`${n} x`)) {
      const veces = ultima === n ? 1 : Number(ultima.split(" x")[1]);
      salida[salida.length - 1] = `${n} x${veces + 1}`;
    } else salida.push(n);
  }
  return salida;
}

// ---------- La conversación: mi pregunta es la tarea del agente ----------
const SISTEMA = () =>
  `${CONTEXTO}\nLo que escribas se manda tal cual por Telegram.\n` +
  "Tus herramientas son las de un servidor MCP: úsalas para todo. Toda cifra sale de una herramienta; " +
  "nunca inventes ni redondees a ojo. Si pides varias predicciones, pídelas a la vez.\n" +
  "Escribe en español de España, en texto plano (sin Markdown, sin asteriscos, sin almohadillas), " +
  "15 líneas como mucho. Fechas en formato DD/MM/AAAA.\n" +
  `Hoy es ${new Intl.DateTimeFormat("es-ES", { timeZone: "Europe/Madrid", dateStyle: "full" }).format(new Date())}.`;

async function agente(pregunta: string, herramientas: Fila[], usadas: string[], hasta: number) {
  const funciones = herramientas.map((h) => ({
    name: h.name,
    description: String(h.description ?? "").slice(0, 1000),
    parameters: paraGemini(h.inputSchema ?? { type: "object", properties: {} }),
  }));
  const contents: Fila[] = [{ role: "user", parts: [{ text: pregunta }] }];
  let modelo = "";
  for (let vuelta = 1; vuelta <= MAX_VUELTAS; vuelta++) {
    if (Date.now() > hasta) return { texto: "Me he quedado sin tiempo antes de terminar. Prueba con una pregunta más concreta.", vueltas: vuelta - 1, modelo, termino: false };
    const d = await gemini({
      systemInstruction: { parts: [{ text: SISTEMA() }] },
      contents,
      tools: [{ functionDeclarations: funciones }],
      generationConfig: { temperature: 0.2 },
    }, modelo);
    modelo = d.modelo;
    const contenido = d.candidates?.[0]?.content;
    if (!contenido?.parts?.length) throw new Error(`Gemini no ha contestado nada en la vuelta ${vuelta}`);
    contents.push(contenido); // tal cual: Gemini 3 necesita sus firmas de vuelta

    const pedidas = contenido.parts.filter((p: Fila) => p.functionCall);
    if (!pedidas.length) return { texto: textoDe(contenido).slice(0, 3500), vueltas: vuelta, modelo, termino: true };

    console.log(JSON.stringify({ vuelta, pide: enOrden(pedidas.map((p: Fila) => p.functionCall.name)) }));
    const respuestas = await Promise.all(pedidas.map(async (p: Fila) => {
      const { name, args, id } = p.functionCall;
      let resultado: any;
      if (usadas.length >= MAX_LLAMADAS) {
        resultado = { error: `Límite de ${MAX_LLAMADAS} llamadas alcanzado: contesta ya con lo que tienes.` };
      } else {
        try {
          resultado = await llamarHerramienta(name, args ?? {}, usadas);
        } catch (e) {
          resultado = { error: limpio(e) }; // el error vuelve a Gemini: puede corregirse
        }
      }
      return { functionResponse: { name, ...(id ? { id } : {}), response: { resultado } } };
    }));
    contents.push({ role: "user", parts: respuestas });
  }
  return { texto: `Me he quedado sin vueltas (${MAX_VUELTAS}) antes de terminar. Prueba con una pregunta más concreta.`, vueltas: MAX_VUELTAS, modelo, termino: false };
}

// "Escribiendo...": mientras trabaja. Si falla, da igual.
async function escribiendo(chatId: string) {
  await fetch(`https://api.telegram.org/bot${env("TELEGRAM_BOT_TOKEN")}/sendChatAction`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ chat_id: chatId, action: "typing" }),
    signal: AbortSignal.timeout(10_000),
  }).then((r) => r.body?.cancel()).catch(() => {});
}

async function contestar(pregunta: string, chat: string) {
  const inicio = Date.now();
  const usadas: string[] = [];
  let paso = "despertar tu MCP";
  try {
    await escribiendo(chat);
    const despertar_s = await despertarMcp();
    paso = "leer las herramientas de tu MCP (tools/list)";
    const herramientas = await listarHerramientas();
    if (!herramientas.length) throw new Error("Tu MCP no tiene ninguna herramienta");
    paso = "el agente";
    const a = await agente(pregunta, herramientas, usadas, inicio + MAX_SEGUNDOS * 1000);
    const segundos = Math.round((Date.now() - inicio) / 1000);
    const pie = usadas.length
      ? `\n\n(${a.modelo}: ${usadas.length} llamadas a mi MCP, ${enOrden(usadas).join(", ")}, ${segundos} s. Datos simulados.)`
      : "";
    paso = "enviar";
    await enviarTelegram((a.texto || "No he sabido contestar. Prueba a preguntarlo de otra forma.") + pie, chat);
    console.log(JSON.stringify({
      ok: true, modelo: a.modelo, modelo_pedido: env("GEMINI_MODEL") || MODELO_POR_DEFECTO,
      herramientas: enOrden(usadas), llamadas_mcp: usadas.length, vueltas: a.vueltas, termino: a.termino,
      despertar_mcp_s: despertar_s, segundos,
    }));
  } catch (e) {
    const error = limpio(e);
    console.error(JSON.stringify({ ok: false, paso, error, herramientas: enOrden(usadas), segundos: Math.round((Date.now() - inicio) / 1000) }));
    await enviarTelegram(`No he podido contestar: ha fallado "${paso}" (${error}).`, chat).catch(() => {});
  }
}

Deno.serve(async (req) => {
  // La puerta: solo Telegram conoce el secreto que le di en setWebhook.
  const secreto = env("TELEGRAM_WEBHOOK_SECRET");
  if (!secreto) return respuesta({ error: "Falta el secreto TELEGRAM_WEBHOOK_SECRET en la función" }, 500);
  if (req.headers.get("x-telegram-bot-api-secret-token") !== secreto) {
    return respuesta({ error: "Falta el secreto o no es el bueno" }, 401);
  }
  if (req.method !== "POST") return respuesta({ error: "Usa POST" }, 405);

  const update = (await req.json().catch(() => null)) ?? {};
  const mensaje = update.message ?? update.edited_message;
  const chat = String(mensaje?.chat?.id ?? "");
  const texto = String(mensaje?.text ?? "").trim();

  // Conversa con cualquier chat privado. A grupos y canales, nada (que nadie meta el bot en un grupo
  // para gastar Gemini). A Telegram, siempre 200, para que no reintente.
  if (!chat || mensaje?.chat?.type !== "private") {
    console.log(JSON.stringify({ ignorado: true, motivo: chat ? "no es un chat privado" : "sin mensaje" }));
    return respuesta({ ok: true });
  }
  if (!texto) {
    EdgeRuntime.waitUntil(enviarTelegram("De momento solo entiendo mensajes de texto.", chat).catch(() => {}));
    return respuesta({ ok: true });
  }
  if (texto === "/start" || texto === "/ayuda") {
    EdgeRuntime.waitUntil(enviarTelegram(`${NOMBRE}\n\n${BIENVENIDA}\n\nMás en ${APP}`, chat).catch(() => {}));
    return respuesta({ ok: true });
  }

  // Contesta 200 a Telegram al momento y trabaja después.
  EdgeRuntime.waitUntil(contestar(texto.slice(0, 1000), chat));
  return respuesta({ ok: true });
});
