---
name: dashboard-architect
description: >-
  Designs and builds decision-grade analytical dashboards, KPI overview screens, executive reports,
  and interactive data visualizations with clean typography, honest charts, full UX states, and
  verified visual polish. Use when the user asks to design, create, redesign, or audit a dashboard,
  analytics view, monitoring screen, or metrics interface.
---

# Dashboard Architect

Follow [playbooks/03-dashboards-and-ui-craft.md](../../playbooks/03-dashboards-and-ui-craft.md) to deliver crisp, decision-grade dashboards instead of generic AI mockups.

## Step-by-Step Workflow

1. **Clarify the Decision Loop First:** Define the user's primary persona, top 4–5 KPIs (with exact formulas & comparison windows), 2–3 diagnostic dimensions (time trend, breakdown/funnel, anomaly/detail table), and concrete actions a viewer can take from the screen.
2. **Design the 3-Layer Grid:**
   - **Header & Controls:** Title, scope/date-range/segment filters, freshness timestamp, export/refresh.
   - **Row 1 (Executive Pulse):** 4–5 KPI cards with `tabular-nums`, unit, comparison delta (color + arrow icon), optional micro-sparkline.
   - **Row 2 (Diagnostics — 12-col grid):** Primary trend chart (8 cols) + complementary sorted horizontal bar / funnel / donut (4 cols).
   - **Row 3 (Actionable Drill-Down):** Sortable, searchable, paginated table or alert feed with click-to-inspect detail drawer.
3. **Separate Pure Data Transforms from UI:**
   - Put aggregations, bucketing, deltas, zero-division guards, and chart series mappers in a pure FP module (`<= 300` lines, unit-tested for empty, zero, `NaN`, and timezone cases).
   - Keep UI components modular (`<= 200` lines each), typed strictly, with zero hardcoded magic colors (use semantic CSS custom properties / design tokens).
4. **Enforce Visual & Chart Honesty:**
   - Restrained palette (clean neutral surfaces + 1 brand accent + semantic status colors only; zero cliché neon-purple AI gradients).
   - Bar charts start Y-axis at `0`; no 3D charts; no >5-slice pie charts; interactive viewport-clamped tooltips; colorblind-safe series colors.
5. **Implement All 5 UX States:** Loading skeletons (zero CLS), Populated, Empty (with reset CTA), Widget-scoped Error boundary (with retry), and Responsive (`1440px`, `1280px`, `768px`, `390px`) + WCAG AA contrast & keyboard access.
6. **Verify Live:** Build cleanly, inspect rendered desktop + mobile viewports in a real browser/DevTools, test filter/sort/tooltip interactions, and confirm zero console or network errors.
