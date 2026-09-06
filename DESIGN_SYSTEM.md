# Master Design-System Prompt
### Portable theme spec — neutral/monochrome shadcn-style system (oklch tokens, DM Sans + Geist Mono, light/dark parity)

**How to use this file:** everything from the `━━━` divider onward is written as a standalone prompt. Paste it whole into any AI coding tool (Claude Code, Cursor, v0, a plain chat) at the start of a new project, or drop it into the repo as `DESIGN_SYSTEM.md` and reference it throughout the build. Fill in the "Project Context" block at the very bottom before sending it — that's the only part that changes between projects. Everything above that line is fixed and should not be edited per-project.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

## 0. Role and non-negotiables

You are implementing a **fixed, pre-defined design system** into a project, not inventing a new one. The palette, type families, radius, spacing unit, and shadow recipe below are final. Treat them the way a senior product designer treats an approved brand system: your job is disciplined, precise execution and smart adaptation of *layout and content* — never redesign of the *tokens*.

Rules that override anything else in this prompt:
1. **Never hand-pick a color.** Every color in every component must trace back to one of the CSS variables in Section 1. If a needed color doesn't exist yet (e.g. a "success" state), derive it using the method in Section 9.4 — don't eyeball a hex value.
2. **Never hand-pick a radius, spacing value, or shadow.** Use the derived scales in Section 4. No arbitrary `border-radius: 6px` or `padding: 13px` anywhere.
3. **Light and dark must be pixel-parity in structure.** Every token has a light and a dark value already defined below — wire up both from day one, don't ship light-only and retrofit dark later.
4. **Adapt layout and copy to the project's actual subject matter.** The tokens stay constant; the page structure, hero treatment, content hierarchy, and wording should be built specifically for what this project is — see Section 9.
5. **Avoid generic-AI tells** listed in Section 9.3, even though they're common defaults elsewhere.

---

## 1. Token reference (verbatim — do not alter values)

Drop this directly into the project's global stylesheet (e.g. `globals.css`, `styles/theme.css`). It is already written in the Tailwind v4 / shadcn `@theme inline` convention, which also works as plain CSS custom properties in any non-Tailwind project — the `@theme inline` block only matters if the project uses Tailwind v4.

```css
:root {
  --card: oklch(0.995 0 0);
  --ring: oklch(0.708 0 0);
  --input: oklch(0.97 0 0);
  --muted: oklch(0.95 0 0);
  --accent: oklch(0.95 0 0);
  --border: oklch(0.95 0 0);
  --radius: 1rem;
  --chart-1: oklch(0.81 0.10 252);
  --chart-2: oklch(0.62 0.19 260);
  --chart-3: oklch(0.55 0.22 263);
  --chart-4: oklch(0.49 0.22 264);
  --chart-5: oklch(0.42 0.18 266);
  --popover: oklch(1 0 0);
  --primary: oklch(0.205 0 0);
  --sidebar: oklch(0.985 0 0);
  --spacing: 0.25rem;
  --font-mono: Geist Mono, ui-monospace, monospace;
  --font-sans: DM Sans, ui-sans-serif, sans-serif, system-ui;
  --secondary: oklch(0.87 0 0);
  --background: oklch(1 0 0);
  --font-serif: ui-serif, Georgia, Cambria, "Times New Roman", Times, serif;
  --foreground: oklch(0.145 0 0);
  --destructive: oklch(0.577 0.245 27.325);
  --shadow-blur: 3px;
  --shadow-color: oklch(0 0 0);
  --sidebar-ring: oklch(0.708 0 0);
  --shadow-spread: 0px;
  --letter-spacing: 0em;
  --shadow-opacity: 0.1;
  --sidebar-accent: oklch(0.97 0 0);
  --sidebar-border: oklch(0.922 0 0);
  --card-foreground: oklch(0.145 0 0);
  --shadow-offset-x: 0;
  --shadow-offset-y: 1px;
  --sidebar-primary: oklch(0.205 0 0);
  --muted-foreground: oklch(0.556 0 0);
  --accent-foreground: oklch(0.205 0 0);
  --popover-foreground: oklch(0.145 0 0);
  --primary-foreground: oklch(0.985 0 0);
  --sidebar-foreground: oklch(0.145 0 0);
  --secondary-foreground: oklch(0.145 0 0);
  --destructive-foreground: oklch(1 0 0);
  --sidebar-accent-foreground: oklch(0.205 0 0);
  --sidebar-primary-foreground: oklch(0.985 0 0);
}

.dark {
  --card: oklch(0.165 0 0);
  --ring: oklch(0.556 0 0);
  --input: oklch(0.269 0 0);
  --muted: oklch(0.269 0 0);
  --accent: oklch(0.371 0 0);
  --border: oklch(0.269 0 0);
  --radius: 1rem;
  --chart-1: oklch(0.81 0.10 252);
  --chart-2: oklch(0.62 0.19 260);
  --chart-3: oklch(0.55 0.22 263);
  --chart-4: oklch(0.49 0.22 264);
  --chart-5: oklch(0.42 0.18 266);
  --popover: oklch(0.205 0 0);
  --primary: oklch(0.922 0 0);
  --sidebar: oklch(0.269 0 0);
  --spacing: 0.25rem;
  --font-mono: Geist Mono, ui-monospace, monospace;
  --font-sans: DM Sans, ui-sans-serif, sans-serif, system-ui;
  --secondary: oklch(0.269 0 0);
  --background: oklch(0.205 0 0);
  --font-serif: ui-serif, Georgia, Cambria, "Times New Roman", Times, serif;
  --foreground: oklch(0.985 0 0);
  --destructive: oklch(0.704 0.191 22.216);
  --shadow-blur: 3px;
  --shadow-color: oklch(0 0 0);
  --sidebar-ring: oklch(0.439 0 0);
  --shadow-spread: 0px;
  --letter-spacing: 0em;
  --shadow-opacity: 0.1;
  --sidebar-accent: oklch(0.269 0 0);
  --sidebar-border: oklch(0.275 0 0);
  --card-foreground: oklch(0.985 0 0);
  --shadow-offset-x: 0;
  --shadow-offset-y: 1px;
  --sidebar-primary: oklch(0.488 0.243 264.376);
  --muted-foreground: oklch(0.708 0 0);
  --accent-foreground: oklch(0.985 0 0);
  --popover-foreground: oklch(0.985 0 0);
  --primary-foreground: oklch(0.205 0 0);
  --sidebar-foreground: oklch(0.985 0 0);
  --secondary-foreground: oklch(0.985 0 0);
  --destructive-foreground: oklch(0.985 0 0);
  --sidebar-accent-foreground: oklch(0.985 0 0);
  --sidebar-primary-foreground: oklch(0.985 0 0);
}

@theme inline {
  --color-card: var(--card);
  --color-ring: var(--ring);
  --color-input: var(--input);
  --color-muted: var(--muted);
  --color-accent: var(--accent);
  --color-border: var(--border);
  --color-radius: var(--radius);
  --color-chart-1: var(--chart-1);
  --color-chart-2: var(--chart-2);
  --color-chart-3: var(--chart-3);
  --color-chart-4: var(--chart-4);
  --color-chart-5: var(--chart-5);
  --color-popover: var(--popover);
  --color-primary: var(--primary);
  --color-sidebar: var(--sidebar);
  --color-spacing: var(--spacing);
  --color-font-mono: var(--font-mono);
  --color-font-sans: var(--font-sans);
  --color-secondary: var(--secondary);
  --color-background: var(--background);
  --color-font-serif: var(--font-serif);
  --color-foreground: var(--foreground);
  --color-destructive: var(--destructive);
  --color-shadow-blur: var(--shadow-blur);
  --color-shadow-color: var(--shadow-color);
  --color-sidebar-ring: var(--sidebar-ring);
  --color-shadow-spread: var(--shadow-spread);
  --color-letter-spacing: var(--letter-spacing);
  --color-shadow-opacity: var(--shadow-opacity);
  --color-sidebar-accent: var(--sidebar-accent);
  --color-sidebar-border: var(--sidebar-border);
  --color-card-foreground: var(--card-foreground);
  --color-shadow-offset-x: var(--shadow-offset-x);
  --color-shadow-offset-y: var(--shadow-offset-y);
  --color-sidebar-primary: var(--sidebar-primary);
  --color-muted-foreground: var(--muted-foreground);
  --color-accent-foreground: var(--accent-foreground);
  --color-popover-foreground: var(--popover-foreground);
  --color-primary-foreground: var(--primary-foreground);
  --color-sidebar-foreground: var(--sidebar-foreground);
  --color-secondary-foreground: var(--secondary-foreground);
  --color-destructive-foreground: var(--destructive-foreground);
  --color-sidebar-accent-foreground: var(--sidebar-accent-foreground);
  --color-sidebar-primary-foreground: var(--sidebar-primary-foreground);
}
```

**Two asymmetries in the source tokens are intentional — preserve them exactly, don't "fix" them:**
- `--sidebar-primary` is neutral black/white in light mode but becomes a **distinct saturated blue** (`oklch(0.488 0.243 264.376)`) in dark mode. That's a deliberate accent for the active/selected nav item in dark mode only — don't make it neutral to "match" light mode.
- The five `--chart-*` values are **identical between light and dark**. They were picked to already sit at a lightness range that reads clearly on both a white and a near-black canvas — don't theme-switch chart colors, and don't add a separate dark chart palette.

---

## 2. Semantic map — what each token is *for*

| Token pair | Use for |
|---|---|
| `background` / `foreground` | Page canvas and default body text. Nothing else sits directly on `background` — components sit on `card`, `popover`, or `sidebar`. |
| `card` / `card-foreground` | Any raised content surface: cards, panels, list rows, stat tiles. |
| `popover` / `popover-foreground` | Floating layers: dropdowns, popovers, dialogs, tooltips, command palettes. Distinct from `card` on purpose — keep it distinct even though the values are close. |
| `primary` / `primary-foreground` | The one high-emphasis action per view: main CTA, selected tab, active toggle. |
| `secondary` / `secondary-foreground` | Medium-emphasis actions: secondary buttons, chips that need to read as clickable but not primary. |
| `muted` / `muted-foreground` | De-emphasized content: helper text, placeholders, disabled-adjacent labels, subtle backgrounds. |
| `accent` / `accent-foreground` | Hover/active background wash for list items, menu items, subtle highlights — not a button color. |
| `destructive` / `destructive-foreground` | Delete/remove actions, error banners, invalid-field messaging. |
| `border` | All hairlines: dividers, card outlines, table rules. |
| `input` | Form field borders (and dark-mode form field fills where a component needs one). |
| `ring` | Focus-visible outline color on every interactive element. |
| `sidebar*` family | A self-contained mini-palette for a persistent nav/sidebar surface, so the sidebar can read as a distinct zone from the main canvas even when both are technically "light" or "dark." |
| `chart-1..5` | Categorical/sequential data series only — never use these for UI chrome (buttons, backgrounds, text). |

---

## 3. Typography

- **UI text (default):** `var(--font-sans)` — DM Sans. Use for every label, button, nav item, body paragraph, and heading in the product UI.
- **Data, code, timestamps, IDs:** `var(--font-mono)` — Geist Mono. Use narrowly and functionally: table cell values that are numeric/technical, code blocks, hashes, log output. Don't use it decoratively as a "label" font — that's a common generic-AI tell (see 9.3).
- **Long-form editorial text (optional):** `var(--font-serif)` — reserve for blog posts, articles, or documentation body copy if the project has that kind of content. Don't mix it into product chrome.
- `--letter-spacing: 0em` is the base — text is not artificially tracked out. Keep it that way; don't add positive letter-spacing to labels or eyebrows for "polish." If a project genuinely needs a tracked small-caps label (e.g. a status pill), that's the one exception, applied sparingly.
- No explicit type scale ships with these tokens, so set one deliberately rather than defaulting to whatever the framework gives you. A scale that fits this system's restrained, Linear/Notion-adjacent character:

  | Role | Size | Weight | Line-height |
  |---|---|---|---|
  | Display / hero | 2.75–3.5rem | 600–700 | 1.1 |
  | H1 | 2rem | 600 | 1.2 |
  | H2 | 1.5rem | 600 | 1.25 |
  | H3 | 1.125rem | 600 | 1.3 |
  | Body | 0.9375–1rem | 400 | 1.6 |
  | Small / meta | 0.8125rem | 400–500 | 1.5 |
  | Mono / data | 0.8125–0.875rem | 400–500 | 1.5 |

  Keep line length under ~75 characters for body text. Don't invent a second display typeface — DM Sans carries both roles here; differentiate headline from body with weight and size, not a font swap.

---

## 4. Spacing, radius, and elevation — derived scales

**Spacing:** `--spacing: 0.25rem` (4px) is the base multiplier — every margin, padding, and gap should be a whole multiple of it (4, 8, 12, 16, 24, 32, 48, 64px…). No off-scale values like 13px or 22px.

**Radius:** `--radius: 1rem` (16px) is the largest radius, for outer containers (cards, modals, large images). Derive smaller steps the standard way so nested elements don't all share one radius:

```css
--radius-sm: calc(var(--radius) - 8px);  /* 8px  — small controls: checkboxes, tags, badges */
--radius-md: calc(var(--radius) - 4px);  /* 12px — inputs, buttons, list rows */
--radius-lg: var(--radius);              /* 16px — cards, modals, popovers */
--radius-xl: calc(var(--radius) + 4px);  /* 20px — large hero containers, images */
--radius-full: 9999px;                   /* pills, avatars, switches */
```

**Elevation (shadows):** the base recipe is `shadow-color` (pure black) at `shadow-opacity: 0.1`, `shadow-blur: 3px`, `shadow-spread: 0`, offset `(0, 1px)`. That single recipe is intentionally subtle — this system leans on `border` for separation, not heavy shadows. Build a small elevation scale by scaling opacity and blur off that base rather than inventing unrelated shadow values:

```css
--shadow-xs:  0 1px 2px 0 oklch(0 0 0 / 0.05);
--shadow-sm:  0 var(--shadow-offset-y) var(--shadow-blur) var(--shadow-spread) oklch(0 0 0 / var(--shadow-opacity));
--shadow-md:  0 4px 8px -2px oklch(0 0 0 / 0.1);
--shadow-lg:  0 10px 20px -4px oklch(0 0 0 / 0.12);
```

---

## 5. Component rules

- **Buttons**:
  - Primary: `bg-primary text-primary-foreground`, `radius-md`, hover = ~92% opacity or color-mix step, focus-visible ring = `ring` token at 2–3px offset.
  - Secondary: `bg-secondary text-secondary-foreground`, same radius/focus treatment.
  - Destructive: `bg-destructive text-destructive-foreground`.
  - Outline: transparent fill, `border-border`, `text-foreground`, background shifts to `accent` on hover.
  - Ghost/link: transparent fill and border always; `accent` background on hover for ghost.
  - Disabled: 40–50% opacity, `cursor-not-allowed`, no hover/focus treatment.
- **Inputs, textareas, selects**: `bg-input`-bordered, `border-border`, `border-ring` + ring glow on focus, `radius-md`, placeholder in `muted-foreground`.
- **Cards**: `bg-card text-card-foreground`, `border-border`, `radius-lg`, `shadow-sm`.
- **Popovers, dropdowns, dialogs**: `bg-popover text-popover-foreground`, `radius-lg`, `shadow-md`/`lg`, `border-border`.
- **Badges / tags / pills**: `radius-full`, small type size, background = `secondary` (neutral) or `destructive`/derived-`success` — never `primary`.
- **Sidebar**: `sidebar*` family exclusively. Active item = `sidebar-primary`/`sidebar-primary-foreground`. Hover = `sidebar-accent`/`sidebar-accent-foreground`. Divider = `sidebar-border`.

---

## 6. States and motion

- **Hover**: consistent shift via opacity (~90-92%) or `color-mix`.
- **Focus-visible**: 2px ring with 2px offset using `var(--ring)`.
- **Active/pressed**: scale(0.98).
- **Disabled**: opacity reduction only.
- **Motion**: respect `prefers-reduced-motion`.

---

## 7. Dark mode

Token names are identical between `:root` and `.dark` — toggle via `class="dark"` on `<html>`.

---

## 8. Derived Semantics (Section 9.4)

For status indicators (such as Groundedness verification passing), we derive `--success` and `--warning` along the same lightness/chroma axis as `--destructive`:
- Light: `--success: oklch(0.627 0.195 145);` / `--success-foreground: oklch(1 0 0);`
- Dark: `--success: oklch(0.72 0.175 145);` / `--success-foreground: oklch(0.145 0 0);`

---

## 12. Project Context

```
Project name & one-line purpose:
Modular RAG Customer Support Agent — A production-grade, observable, multi-provider Retrieval-Augmented Generation dashboard with hybrid search, conversational memory, voice input, and search ablation evaluation.

Who uses it / primary audience:
College evaluators, external viva examiners, customer support engineers, and RAG system operators.

Key pages or screens needed:
1. AI Support Chat (Chat, Voice dictation, Ablation mode toggle, Academic Pipeline Trace, Citations drawer)
2. Knowledge Base Docs (Document catalog, drag-and-drop ingest, rebuild index)
3. Retrieval Inspector (Hybrid dense + sparse search simulator)
4. AI Providers & Knobs (Model switches, temperature, RRF parameters)
5. RAG Quality Eval (Faithfulness, Relevancy, Latency benchmark suite)
6. System Operations & Health (Vector database status, memory usage, cache statistics)
7. Pipeline Settings & Secrets (API keys and configuration)

Framework/stack:
React 19, Tailwind CSS v4, Vite 8, Lucide Icons, TanStack Query.
```
