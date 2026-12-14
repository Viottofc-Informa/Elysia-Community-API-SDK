# Elysia Image Generation — Test Report

> **Date:** 2026-09-04  
> **SDK:** elysia-community-api v0.1.0  
> **Environment:** Production (`https://api.ai.informa.com`)  
> **Models tested:** gpt-5, gpt-4o, gpt-5-mini (all Azure)

> **Model names in this report are historical.** Written against SDK v0.1.0,
> before the v2.0.0 resync. None of the three models above is usable today:
> `gpt-5` and `gpt-5-mini` were withdrawn, and `gpt-4o` is rejected at runtime
> with 422. The SVG findings still hold — substitute `gpt-5.4` or a Claude
> Sonnet model, which generate inline SVG the same way. Current model list:
> [architecture/spec.md](architecture/spec.md).

---

## Executive Summary

**A Elysia suporta 2 formas de geração de imagem, com capacidades fundamentalmente diferentes:**

| Método | Tipo | Funciona via API? | Qualidade |
|--------|------|-------------------|-----------|
| **SVG inline via Chat API** | Vetorial | ✅ **SIM** | Alta — SVGs escaláveis, limpos, válidos |
| **Image Generator App** | Bitmap (PNG/JPG) | ❌ NÃO | Somente via UI da Elysia |

---

## 1. SVG via Chat API — **Funciona Perfeitamente** ✅

### Como funciona

Os modelos GPT-5 e GPT-4o geram código SVG inline como resposta às perguntas. Basta pedir
por "SVG" no prompt. O SVG vem embutido na resposta de texto e pode ser extraído e salvo
como arquivo `.svg`.

### Exemplos gerados

| Arquivo | Descrição | Tamanho |
|---------|-----------|---------|
| `1_logo_1.svg` | Logo "Nexus" — ícone + wordmark | 1,017 bytes |
| `2_icon_1.svg` | Ícone de lâmpada com engrenagens | 2,990 bytes |
| `3_barchart_1.svg` | Gráfico de barras Q1-Q4 com eixos, grid, labels | 3,900 bytes |
| `4_rocket_1.svg` | Foguete decolando | 7,044 bytes |
| `5_badge_1.svg` | Emblema circular "PREMIUM" | 2,033 bytes |

**Qualidade dos SVGs:** Todos são válidos, bem formatados, com viewBox, aria-labels,
cores profissionais, e escaláveis para qualquer resolução.

### Prompt pattern

```
"Generate a [what] as SVG."
"Create an icon of [subject] as SVG."
"Draw a [chart/diagram] showing [data] as SVG."
"Generate a logo for [company] as SVG."
```

### Código para extrair

```python
import re

def extract_svgs(text: str) -> list[str]:
    """Extrai todos os SVGs de uma resposta de chat"""
    return re.findall(r'<svg[\s\S]*?</svg>', text, re.IGNORECASE)

# Uso com o SDK
from elysia_community_api import ElysiaClient
client = ElysiaClient()
response = client.chat.complete(query="Generate a cat icon as SVG")
svgs = extract_svgs(response.answer)
for i, svg in enumerate(svgs):
    Path(f"output_{i}.svg").write_text(svg)
```

---

## 2. Image Generator App — **Somente UI** ❌

### Evidência

1. **Nenhum endpoint de API encontrado** — Testei 8 padrões de URL:
   - `/v1/ai/image/generate` → 404
   - `/v1/ai/images/generate` → 404
   - `/v1/ai/image-generator` → 404
   - `/v1/ai/image-generator/generate` → 404
   - `/v1/ai/generator/image` → 404
   - `/v1/apps/image-generator/generate` → 404
   - `/v1/ai/apps/image-generator` → 404
   - `/v1/ai/image-generator/completion` → 404

2. **Modelos confirmam** — Perguntei ao GPT-5 e GPT-5-mini: ambos dizem que o
   Image Generator só está disponível via UI (App Store > Apps by Informa >
   Image Generator > Launch App).

3. **Chat não gera bitmaps** — A API de chat não tem acesso ao DALL-E/GPT Image.
   O modelo responde: "I can't generate actual images in this chat."

### Como acessar (UI only)

```
Elysia → App Store → Apps by Informa → Image Generator → Launch App
→ Digitar prompt na Prompt Bar → Download ou Copy
```

Modelo usado: **GPT Image 1.5**

---

## 3. Resumo Visual

```
┌─────────────────────────────────────────────────────┐
│              ELYSIA IMAGE CAPABILITIES               │
├──────────────────┬──────────────────────────────────┤
│   SVG via Chat   │   Bitmap via Image Generator     │
│   API ✅         │   App ❌ (UI only)               │
├──────────────────┼──────────────────────────────────┤
│ Modelos: GPT-5,  │ Modelo: GPT Image 1.5            │
│ GPT-4o,          │ Acesso: App Store → Launch App   │
│ GPT-5-mini       │ API: NÃO DISPONÍVEL              │
├──────────────────┼──────────────────────────────────┤
│ Formatos: SVG    │ Formatos: PNG, JPG                │
│ Resolução: ∞     │ Resolução: configurável          │
│ (vetorial)       │ (bitmap)                         │
├──────────────────┼──────────────────────────────────┤
│ Bom para:        │ Bom para:                        │
│ • Logos/icons    │ • Fotos realistas                │
│ • Diagramas      │ • Ilustrações complexas          │
│ • Charts/gráficos│ • Texturas/backgrounds           │
│ • Badges/emblems │ • Concept art                    │
│ • Fluxogramas    │ • Mockups                        │
└──────────────────┴──────────────────────────────────┘
```

---

## 4. Recomendações

### Para uso programático (hoje):
- **SVG inline funciona** — para diagramas, ícones, logos, charts, use o Chat API
- Extraia com regex, salve como `.svg` — pronto para uso

### Para o futuro:
- Solicitar ao time Elysia que exponha o Image Generator como API endpoint
- Proposta de endpoint: `POST /v1/ai/image-generator/generate` com payload:
  ```json
  {
    "prompt": "a blue robot holding a flower",
    "size": "1024x1024",
    "format": "png"
  }
  ```
  Retornando: `{"url": "https://...", "base64": "..."}`

---

## 5. Test Scripts

- `test_image_generation.py` — V1: Probe inicial (6 testes)
- `test_image_generation_v2.py` — V2: Extração de SVGs + probe profundo (3 fases)

Ambos em `elysia-community-api/`.