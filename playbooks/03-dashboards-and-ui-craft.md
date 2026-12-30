# Playbook 03. High-Craft Dashboards, Analytics UI & Data Visualization

AI-generated dashboards fail when they look like generic purple-gradient mockups stuffed with random KPI cards, unreadable charts, fake hardcoded numbers, and broken mobile layouts. Build **decision-grade, ultra-clean, high-signal dashboards** that feel crafted by a senior product designer + staff frontend engineer.

## 1. Information Hierarchy (The 3-Layer Decision Layout)

Every great dashboard answers three questions from top to bottom in under 5 seconds:

1. **Layer 1 — Executive Pulse (Top Row, max 4–5 KPI cards):**
   - One primary metric per card (large `tabular-nums` value), clear unit, comparison delta (`+12.4% vs prev 7d` with semantic color AND arrow icon — never color alone), and optional subtle micro-sparkline.
   - Global controls bar anchored cleanly at top: Date Range picker, key segment filter(s), data freshness timestamp (`Updated 2m ago`), and refresh/export action.
2. **Layer 2 — Diagnostic Trends & Breakdown (Middle Row, 12-col CSS Grid):**
   - Primary focus chart (8 cols) paired with complementary breakdown / funnel / distribution panel (4 cols).
   - Every chart has a crisp **insight-oriented title** + subtitle describing the exact metric definition and time grain (e.g., *"Daily Active Users — 7-day rolling average, UTC"*).
3. **Layer 3 — Actionable Detail & Drill-Down (Bottom Row):**
   - Sortable, filterable, paginated data table (or alerts/anomalies feed) with row click -> slide-over detail drawer or direct action. Users should be able to go from anomaly -> root cause -> action without leaving the screen.

## 2. Chart Selection & Data Honesty Rules

Choose the chart that matches the analytical question — **never use 3D charts, radar spiderwebs, or 12-slice pie charts**:

| Analytical Question | Best Chart | Avoid |
|---|---|---|
| Change over time (continuous) | Line / Area chart (direct series labels, subtle gridlines) | Stacked 3D bars, pie charts |
| Comparing categories (<= 8) | Horizontal Bar chart (sorted descending, direct value labels) | Rotated diagonal X-axis labels |
| Part-to-whole (<= 5 parts) | Stacked horizontal 100% bar or clean Donut with center total | Pie chart with > 5 slices |
| Correlation / Outliers | Scatter plot with trendline or quadrant guides | Dual-axis spaghetti line charts |
| Conversion / Drop-off | Funnel bar chart with step-to-step `%` conversion badges | Unlabeled vertical bars |
| Activity density / SLA | Heatmap calendar / matrix with perceptually uniform sequential scale | Rainbow (`jet`) palettes |

**Data Honesty Invariants:**
- Bar charts MUST start their Y-axis at `0`. Line charts with non-zero baselines must show an explicit baseline annotation.
- Use `font-variant-numeric: tabular-nums` on every number, KPI, axis tick, and table cell so columns align vertically and numbers don't jitter on live updates.
- Format numbers humanly (`12.4K`, `$1.28M`, `99.94%`, `142 ms`) with exact full precision inside hover tooltips.

## 3. Visual Polish & Anti-Slop Design System

- **Restrained Intentional Palette:** Pick **one** crisp neutral surface hierarchy (clean light mode `#F8FAFC`/`#FFFFFF`/`#0F172A` OR true high-contrast dark slate `#0B1120`/`#111827`/`#F8FAFC`), **one** primary brand accent, and semantic status colors (`success`, `warning`, `danger`, `info`) reserved strictly for meaning. **Avoid cliché neon-purple-on-black AI gradients and glowing drop shadows.**
- **Typography & Spacing Rhythm:** Generous whitespace (`16px–24px` card padding, `16px–20px` grid gaps, `1px` crisp low-contrast borders instead of heavy shadows). Max 2 font families (clean geometric/humanist sans + monospace for IDs/codes/SQL/timestamps).
- **Chart Hygiene:** Low-opacity horizontal gridlines only, no chart junk/boxes around legends, interactive crosshair tooltips that stay within viewport bounds, colorblind-safe categorical palette (e.g., Okabe-Ito or carefully tested 5-color categorical set).

## 4. Complete UX State Coverage (Zero Half-Baked UI)

Состояния интерфейса аналитической панели. Проверь загрузку, вид с данными, пустую выдачу, ошибку и частичный сбой. На каждом этапе проверь адаптивность и доступность, в том числе управление с клавиатуры.

Every widget, chart, and table must explicitly implement all **5 states**:
1. **Loading:** Layout-matching skeleton shimmer (zero layout shift / CLS).
2. **Populated:** Crisp real/typed data with working filters, sort, and hover/focus tooltips.
3. **Empty (No Data / Zero Filter Matches):** Helpful illustration/icon + clear explanation + one-click *"Reset filters"* or *"Connect data source"* CTA.
4. **Error / Partial Failure:** Widget-scoped error boundary so one failing metric card never crashes the entire dashboard; clear retry button without exposing raw stack traces.
5. **Responsive & Accessible:** Clean reflow at Desktop (`1440px`), Laptop (`1280px`), Tablet (`768px`), and Mobile (`390px`); full keyboard navigation, `aria-label` on icon buttons, WCAG AA contrast (`>= 4.5:1` text, `>= 3:1` graphical UI).

## 5. Architecture & Verification for Dashboards

- **Decouple Data & Transforms from View:** Keep aggregations, date bucketing, percentage deltas, and chart series builders in a **pure FP selector module** (unit-tested for empty arrays, zero denominators, `NaN`/`Infinity`, timezone edges) separate from React/UI components (`<= 200` lines per component).
- **Live Browser Verification:** Always visually inspect the rendered dashboard in a real browser (or dev server + DevTools) across desktop and mobile viewports, verifying zero console errors, zero horizontal overflow, working filter/sort interactions, and clean typography before declaring done.
