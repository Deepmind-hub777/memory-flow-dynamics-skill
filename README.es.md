[English](README.md) | [简体中文](README.zh-CN.md) | [ภาษาไทย](README.th.md) | [العربية](README.ar.md) | [فارسی](README.fa.md) | [Español](README.es.md)

# memory-flow-dynamics · Inspector de Canales de Memoria

**Inspector determinista de gobernanza de memoria para agentes de IA.**
Verifica la reproducibilidad byte a byte, detecta atascos de canal y bloquea filtraciones de credenciales — usando solo la biblioteca estándar de Python 3, sin dependencias externas.

> **Lee esto primero**
>
> 1. **Impulsado por registro**: Esta herramienta audita entradas de corpus registradas en `scripts/wuxing_sandbox.py`. **NO analiza archivos PDF sin procesar** ni extrae eventos de documentos arbitrarios.
> 2. **Límite estricto**: Garantizamos **misma entrada = misma salida, reproducibilidad y auditabilidad**. **NO prometemos precisión del modelo ni cero alucinaciones**.

---

## Inicio rápido (verificación en 10 minutos)

```bash
git clone https://github.com/Deepmind-hub777/memory-flow-dynamics-skill.git
cd memory-flow-dynamics-skill

# 1. Comprobación determinista byte a byte
python3 scripts/wuxing_sandbox.py --self-test > /tmp/a.txt
python3 scripts/wuxing_sandbox.py --self-test > /tmp/b.txt
cmp /tmp/a.txt /tmp/b.txt && echo IDENTICAL

# 2. Ejecutar el caso práctico de 10 minutos (canal atascado + .docx sintético con token)
python3 examples/case-clogged-and-leak/run_case.py

# 3. Escanear un archivo con la compuerta de credenciales G1
python3 scripts/wuxing_sandbox.py --scan-file path/to/file.docx
```

## Línea base pública (detente si algún valor no coincide)

| Verificación | Línea base esperada |
|---|---|
| `--self-test` × 2 (`cmp`) | `IDENTICAL` byte a byte |
| `scripts/wuxing_sandbox.py` | 41,970 B, SHA-256 `1f32725b…` |
| `simulation/events/wuxing_events.jsonl` (generado por `--out`) | 71 líneas, SHA-256 `31531e32…` |
| Canal escalonado (`--stagger`) | `C_den` 0.5000–0.6667, `gold_hist`: `normal: 44`, `clogged: 0` |
| Canal de repetición (`--no-stagger`) | `C_den` 1.0, `clogged: 1` / `normal: 16` por canal |
| Detección en G1 | `BLOCKED_CREDENTIAL`, `admitted_events=0`, solo `<REDACTED>` (0 ecos del token) |

## Cuatro compuertas estrictas (G1–G5)

- **G1 (Compuerta de credenciales)**: Escanea texto plano y XML descomprimido de `.docx/.xlsx/.pptx` (`word|xl|ppt/*.xml`). Bloquea `ghp_`, `github_pat_`, `ghs_`, `sk-`, `AKIA` y `PRIVATE KEY` con `admitted_events=0` y registra únicamente `<REDACTED>`.
- **G3 (Programación escalonada)**: Limita a 1 átomo nuevo por canal y ronda (`base_i = i mod 5`, `stride = 5`), aislando las repeticiones por lotes en el canal replay.
- **G4 (Calibración offline E3)**: Marca `R_p^pool = 1.0` fuera de línea como `STUB_BIAS (unavailable offline)`. Usa únicamente `R_p^conv` para comparar sedimentación.
- **G5 (Bloqueo de línea base)**: Mantiene intactos los hashes SHA-256 de los archivos base; cualquier función nueva debe ir en archivos separados.

## Integración CI y plantilla de auditoría

- **GitHub Action**: añade `uses: Deepmind-hub777/memory-flow-dynamics-skill@main` para ejecutar G1, G5 y `--self-test` en cada PR.
- **Informe de auditoría**: usa `templates/audit-report-template.md` (ejemplo relleno en `examples/case-clogged-and-leak/sample-audit-report.md`).
- **Agent Skill**: carga `SKILL.md` directamente en flujos de Claude, Gemini, Codex o Doubao.

## Licencia

Código MIT; documentación CC BY 4.0. Ver `LICENSE`.
