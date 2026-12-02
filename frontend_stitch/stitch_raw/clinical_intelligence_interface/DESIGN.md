---
name: Clinical Intelligence Interface
colors:
  surface: '#faf8ff'
  surface-dim: '#d2d9f4'
  surface-bright: '#faf8ff'
  surface-container-lowest: '#ffffff'
  surface-container-low: '#f2f3ff'
  surface-container: '#eaedff'
  surface-container-high: '#e2e7ff'
  surface-container-highest: '#dae2fd'
  on-surface: '#131b2e'
  on-surface-variant: '#3e4947'
  inverse-surface: '#283044'
  inverse-on-surface: '#eef0ff'
  outline: '#6e7977'
  outline-variant: '#bdc9c6'
  surface-tint: '#006a63'
  primary: '#005c55'
  on-primary: '#ffffff'
  primary-container: '#0f766e'
  on-primary-container: '#a3faef'
  inverse-primary: '#80d5cb'
  secondary: '#006a61'
  on-secondary: '#ffffff'
  secondary-container: '#86f2e4'
  on-secondary-container: '#006f66'
  tertiary: '#005683'
  on-tertiary: '#ffffff'
  tertiary-container: '#006fa8'
  on-tertiary-container: '#dbecff'
  error: '#ba1a1a'
  on-error: '#ffffff'
  error-container: '#ffdad6'
  on-error-container: '#93000a'
  primary-fixed: '#9cf2e8'
  primary-fixed-dim: '#80d5cb'
  on-primary-fixed: '#00201d'
  on-primary-fixed-variant: '#00504a'
  secondary-fixed: '#89f5e7'
  secondary-fixed-dim: '#6bd8cb'
  on-secondary-fixed: '#00201d'
  on-secondary-fixed-variant: '#005049'
  tertiary-fixed: '#cce5ff'
  tertiary-fixed-dim: '#93ccff'
  on-tertiary-fixed: '#001d31'
  on-tertiary-fixed-variant: '#004b73'
  background: '#faf8ff'
  on-background: '#131b2e'
  surface-variant: '#dae2fd'
typography:
  headline-xl:
    fontFamily: Inter
    fontSize: 2.25rem
    fontWeight: '600'
    lineHeight: 2.75rem
    letterSpacing: -0.025em
  headline-xl-mobile:
    fontFamily: Inter
    fontSize: 1.75rem
    fontWeight: '600'
    lineHeight: 2.25rem
    letterSpacing: -0.02em
  headline-lg:
    fontFamily: Inter
    fontSize: 1.5rem
    fontWeight: '600'
    lineHeight: 2rem
    letterSpacing: -0.02em
  headline-md:
    fontFamily: Inter
    fontSize: 1.25rem
    fontWeight: '600'
    lineHeight: 1.75rem
    letterSpacing: -0.015em
  headline-sm:
    fontFamily: Inter
    fontSize: 1.125rem
    fontWeight: '600'
    lineHeight: 1.5rem
    letterSpacing: -0.01em
  body-lg:
    fontFamily: Inter
    fontSize: 1rem
    fontWeight: '400'
    lineHeight: 1.625rem
    letterSpacing: 0em
  body-md:
    fontFamily: Inter
    fontSize: 0.875rem
    fontWeight: '400'
    lineHeight: 1.5rem
    letterSpacing: 0em
  body-sm:
    fontFamily: Inter
    fontSize: 0.8125rem
    fontWeight: '400'
    lineHeight: 1.25rem
    letterSpacing: 0.005em
  label-md:
    fontFamily: Inter
    fontSize: 0.875rem
    fontWeight: '500'
    lineHeight: 1.25rem
    letterSpacing: 0.01em
  label-sm:
    fontFamily: Inter
    fontSize: 0.75rem
    fontWeight: '500'
    lineHeight: 1rem
    letterSpacing: 0.02em
  data-metric:
    fontFamily: Inter
    fontSize: 0.875rem
    fontWeight: '600'
    lineHeight: 1.25rem
    letterSpacing: -0.01em
  data-mono:
    fontFamily: JetBrains Mono
    fontSize: 0.75rem
    fontWeight: '500'
    lineHeight: 1rem
    letterSpacing: 0.01em
rounded:
  sm: 0.25rem
  DEFAULT: 0.5rem
  md: 0.75rem
  lg: 1rem
  xl: 1.5rem
  full: 9999px
spacing:
  gutter: 1rem
  gutter-desktop: 1.5rem
  margin: 1rem
  margin-desktop: 2rem
  space-xs: 0.25rem
  space-sm: 0.5rem
  space-md: 0.75rem
  space-lg: 1.25rem
  space-xl: 1.75rem
---

## Brand & Style

This design system establishes an ultra-precise, mission-critical workspace for physicians, nursing supervisors, and clinical operations leaders interacting with real-time multi-agent intelligence. 

The aesthetic is anchored in **Clinical Precision & Modern Enterprise Clarity**: crisp, sterile whites paired with deep slate structural contrasts and clinical teal anchors. It eschews frivolous decoration in favor of high-legibility typographic hierarchies, deliberate spatial rhythms, and definitive validation states. The interface communicates grounded authority, rapid triage readability, and zero-ambiguity telemetry.

### Emotional Tenets
- **Cognitive Calm & High Acuity:** Relieves sensory fatigue during intense clinical shifts while maintaining razor-sharp contrast for rapid scanning.
- **Epistemic Transparency:** Real-time multi-agent reasoning, latency figures, grounding citations, and faith scores are exposed cleanly to instill unwavering diagnostic confidence.
- **Sterile Modernity:** Balanced whitespace, structural hairline borders, and calibrated micro-interactions mirror physical diagnostic apparatus and surgical software precision.

## Colors

The palette balances clean clinical illumination with surgical contrast. Deep teal serves as the primary anchor of intelligence and user actions, backed by cool slates that guarantee WCAG AAA/AA readability across high-ambient lighting environments such as ER bays and workstation monitors.

### Semantic & Clinical Accents
- **Primary Teal (`#0F766E`, `#0D9488`):** Agent interaction, primary triggers, and synthesized diagnostic outputs.
- **Agent Intelligence & Retrieval Cyan (`#0284C7`, `#38BDF8`):** Vector search lookups, active LLM stream states, and telemetry data.
- **Verification & Faithfulness (`#059669` / `#10B981`):** Grounded evidence, validated clinical guidelines, verified cross-references.
- **Clinical Risk & Ambiguity:**
  - Alert / Hallucination Risk: Amber (`#D97706` / `#F59E0B`).
  - Critical Contraindication / Divergence: Crimson (`#DC2626` / `#EF4444`).
- **Surface Foundations:** Background `canvas` (`#F8FAFC`), elevated panel `surface` (`#FFFFFF`), muted structural borders (`#E2E8F0`), and secondary slates (`#64748B`, `#334155`).

## Typography

The type system prioritizes non-ambiguous character distinction (e.g., distinguishing `1`, `l`, and `I` seamlessly) and high-density legibility under stressful multi-window monitoring.

- **Typeface Selection:** Inter is utilized across all core interface surfaces, leveraging OpenType features: `tnum` (tabular figures) for EHR vitals, lab results, model token rates, and latency counters; `cv05` and `cv08` for enhanced uppercase/lowercase character discernment.
- **Monospace Ancillary (`JetBrains Mono`):** Dedicated to technical provenance indicators, token usage metrics, latency timings (`24ms`), and raw HL7/FHIR message inspect payloads.
- **Hierarchy Rules:** Clinical diagnoses and copilot summaries use `headline-sm` and `body-md` for maximum density without visual crowding.

## Layout & Spacing

A strictly systematic 4px/8px incremental grid drives spatial rhythm, balancing multi-column clinical charts, concurrent AI multi-agent trace streams, and patient summary panels.

### Layout Mechanics
- **Grid Architecture:** Multi-pane adaptive framework. On desktop, a 16-column flexible layout partitions Patient Context (4 columns), Collaborative Agent Workspace (8 columns), and Knowledge Retrieval / Audit Citations (4 columns).
- **Responsive Adaptations:**
  - **Desktop (>=1280px):** Three-tier parallel canvas with fixed contextual sidecars and fluid central reasoning thread. Gutter: `1.5rem`, Outer Margin: `2rem`.
  - **Tablet / Mobile Workstation (768px - 1279px):** Two-tier layout. Patient Context docks to a high-density sticky header bar; reasoning and citations split via tabbed paneling. Gutter: `1rem`, Outer Margin: `1.5rem`.
  - **Mobile (<768px):** Single-column stacked stream prioritizing urgent alerts and agent chat input. Gutter: `0.75rem`, Outer Margin: `1rem`.
- **Internal Density:** Components utilize tight internal gaps (`space-xs` and `space-sm`) to maximize visible patient record surface area.

## Elevation & Depth

Visual hierarchy uses a refined hybrid of **low-contrast outlines** and **subtle ambient shadows** to evoke sterile optical glass without causing perceptual distraction or blurring visual boundaries.

### Layering Strategy
- **Layer 0 (Canvas):** Ground base `#F8FAFC`. Zero elevation, non-interactive backdrop.
- **Layer 1 (Card & Module Surfaces):** Solid `#FFFFFF`, bordered with 1px `#E2E8F0`. Shadow: `0 1px 2px 0 rgba(15, 23, 42, 0.04)`.
- **Layer 2 (Floating Action & Agent Reasoning Modals):** Solid `#FFFFFF`, 1px `#CBD5E1` border. Shadow: `0 4px 12px -2px rgba(15, 23, 42, 0.08), 0 2px 4px -1px rgba(15, 23, 42, 0.04)`.
- **Layer 3 (Critical Clinical Overlays / Interrupts):** Elevated backdrop sheet with `rgba(15, 23, 42, 0.4)` blur mask (backdrop-filter: `blur(4px)`), surface elevated with `0 20px 25px -5px rgba(15, 23, 42, 0.12), 0 8px 10px -6px rgba(15, 23, 42, 0.06)`.
- **Agent Active Streaming Border:** 1px solid `#0D9488` with a soft outer ring: `0 0 0 2px rgba(13, 148, 136, 0.15)`.

## Shapes

The shape hierarchy employs a disciplined, balanced geometry (`roundedness: 2`). Radii remain tight and deliberate: standard controls, input fields, and metric tiles leverage 0.5rem (`8px`), while containment cards, diagnostic modals, and agent thought containers scale to `rounded-lg` (`1rem / 16px`) and `rounded-xl` (`1.5rem / 24px`).

- **Base Elements (Buttons, Inputs, Badges, Tabs):** `0.5rem` (8px). Maintains structure and fits snugly alongside EHR data grids.
- **Structured Panels & Cards:** `1rem` (16px). Softens large modules while keeping visual division precise.
- **Overlays & Slide-over Sheets:** `1.5rem` (24px) on leading interior corners for progressive disclosure.
- **Status Indicators & Micro-Chips:** Pill format (`9999px`) reserved strictly for status chips (e.g., grounding scores, active triage tags).

## Components

### Buttons
- **Primary Clinical Action:** Solid `#0F766E` background, `#FFFFFF` text, `0.5rem` border-radius, medium weight font. Focus state: `ring-2 ring-teal-500 ring-offset-2`. Hover: `#115E59`.
- **Secondary / Agent Tool Trigger:** Transparent background, 1px `#CBD5E1` border, `#0F172A` text. Hover: `#F1F5F9`.
- **Destructive / Flag Risk:** `#FEF2F2` background, 1px `#FCA5A5` border, `#991B1B` text. Hover: `#FEE2E2`.
- **Micro Citation Trigger:** Compact inline button (`0.25rem` padding, `0.375rem` radius) referencing medical literature (e.g., `[PubMed: 382910]`), styled in soft slate-teal tint with active underline.

### Input Fields & Multi-Agent Prompt Console
- **Default State:** `#FFFFFF` background, 1px `#CBD5E1` border, `#0F172A` text, placeholder `#94A3B8`. Radius: `0.5rem`.
- **Active Reasoning / LLM Focus:** Transition to 1px `#0D9488` border with `box-shadow: 0 0 0 3px rgba(13, 148, 136, 0.15)`.
- **Context Attachment Strip:** Integrated bottom or top docking strip inside the input field that displays FHIR resources, lab panels, or imaging attachments as removable compact chips.

### Chips & Clinical Metadata Badges
- **Faithful / Grounded Status:** Pill-shaped, `#ECFDF5` background, 1px `#A7F3D0` border, `#065F46` label with a solid `6px` circular green pulse dot.
- **Hallucination / Ambiguity Alert:** Pill-shaped, `#FFFBEB` background, 1px `#FDE68A` border, `#92400E` label with an amber caution glyph.
- **Agent Role Chip (e.g., "PharmAgent", "DiagnosticSynthesis"):** Slate-tinted badge (`#F1F5F9` background, `#334155` text) featuring monospace metadata tags for model identification and latency (`280ms`).

### Cards & Multi-Agent Accordions
- **Clinical Card:** `#FFFFFF` background, hairline border `1px solid #E2E8F0`, `1rem` radius. Header separated by a subtle `#F1F5F9` divider.
- **Agent Reasoning Step Container:** Nested within conversation cards using `#F8FAFC` background, 1px left border indicator (`2px solid #0D9488`), displaying step-by-step consensus verification with expandable tool inspection trees.

### Checkboxes & Radio Controls
- **Geometry:** 16px square (checkbox) and 16px circle (radio). Border: 1.5px `#94A3B8`.
- **Checked State:** Background `#0F766E` with crisp white checkmark or center pip. Zero fuzzy outer glow; clean instant transition.

### Telemetry & Latency Pill Counters
- **Display Metric:** Micro-surfaces displaying live agent parameters (`temp: 0.1`, `faithfulness: 99.4%`, `latency: 42ms`) set in `JetBrains Mono`, featuring neutral slate containers (`#F1F5F9`) and high-contrast `#334155` values for instant auditability.