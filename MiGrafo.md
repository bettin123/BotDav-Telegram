# MiGrafo

Tipo: grafo de conocimiento del proyecto `TelegramBot`
Estado: generado el 2026-09-04
Fuente: carpeta local `c:\Users\Hewlett-Packard\Desktop\Entorno\TelegramBot`

> Esta nota representa la información como una red de nodos y relaciones que Obsidian puede visualizar. No es una red neuronal entrenada: para eso harían falta embeddings, un índice vectorial y un modelo de inferencia.

## Nodo raíz

- [[TelegramBot]]

## Nodos del sistema

- [[agente_completo.py]]: userbot de Telethon que lee conversaciones, solicita respuestas a Groq y archiva grupos.
- [[bot.py]]: bot de Telegram basado en `python-telegram-bot`; mantiene historial conversacional temporal y envía notificaciones.
- [[userbot_archivar.py]]: userbot de Telethon dedicado a archivar grupos salvo una excepción.
- [[.env]]: configuración sensible y credenciales. No se copia ningún valor aquí.
- [[sesion_steven.session]]: sesión local de Telethon. Es un artefacto sensible/binario y no se indexa semánticamente.

## Relaciones

```mermaid
graph TD
    TelegramBot --> agente_completo.py
    TelegramBot --> bot.py
    TelegramBot --> userbot_archivar.py
    TelegramBot --> .env
    TelegramBot --> sesion_steven.session
    agente_completo.py -->|lee credenciales| .env
    agente_completo.py -->|usa sesión| sesion_steven.session
    agente_completo.py -->|consulta| Groq
    agente_completo.py -->|automatiza| Telegram
    agente_completo.py -->|lee historial| Conversación
    agente_completo.py -->|archiva| Grupos
    bot.py -->|lee credenciales| .env
    bot.py -->|consulta| Groq
    bot.py -->|gestiona| Telegram
    bot.py -->|mantiene temporalmente| Historial
    bot.py -->|envía| Notificación
    userbot_archivar.py -->|lee credenciales| .env
    userbot_archivar.py -->|usa sesión| sesion_steven.session
    userbot_archivar.py -->|automatiza| Telegram
    userbot_archivar.py -->|archiva| Grupos
```

## Entidades conceptuales

### Telegram

Servicio externo que recibe y envía mensajes. Es utilizado por `agente_completo.py`, `bot.py` y `userbot_archivar.py`.

### Groq

Proveedor de inferencia compatible con la API de OpenAI. Los scripts lo consultan mediante `GROQ_API_KEY` y el modelo `openai/gpt-oss-20b`.

### Conversación

Conjunto de mensajes recientes que `agente_completo.py` transforma en contexto para generar una respuesta.

### Historial

Memoria temporal en RAM de `bot.py`, limitada a los últimos mensajes por chat. No es persistente ni un grafo.

### Grupos

Diálogos de Telegram que pueden archivarse. `agente_completo.py` excluye `Cupones Udemy`; `userbot_archivar.py` usa la misma excepción por defecto.

### Configuración sensible

`.env` contiene tokens, claves y datos de conexión. Debe permanecer fuera del grafo público, fuera de Git y fuera de cualquier índice semántico compartido.

## Índice de información

| Nodo | Tipo | Persistencia | Dependencias |
|---|---|---|---|
| `agente_completo.py` | automatización | código local | Telethon, OpenAI, `.env`, sesión |
| `bot.py` | bot conversacional | historial en RAM | python-telegram-bot, OpenAI, `.env` |
| `userbot_archivar.py` | automatización | código local | Telethon, OpenAI, `.env`, sesión |
| `.env` | configuración | archivo local | credenciales externas |
| `sesion_steven.session` | sesión | archivo local | cuenta de Telegram |

## Próximo paso para una red neuronal semántica

1. Extraer entidades y relaciones de los mensajes, excluyendo secretos.
2. Generar embeddings por nodo o fragmento.
3. Guardar los vectores en un índice compatible con el sistema de información.
4. Recuperar los nodos relacionados antes de consultar al modelo.

## Seguridad

Los secretos de `.env` no se incluyen en esta nota. Como fueron expuestos durante la conversación, deben revocarse y regenerarse antes de usar el sistema en producción.
