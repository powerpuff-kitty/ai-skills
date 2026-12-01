# Sources and provenance

Reviewed 2026-12-01. The workflow, task-based catalogue and examples in this skill
are independently authored. External references support specific methods; they
are not runtime dependencies or permission to copy third-party assets.

## Starting reference

- [Holistics: Types of charts](https://www.holistics.io/blog/types-of-charts/)
  prompted the requested breadth of coverage. Use it as a discovery inventory,
  not an authority for statistical inference. No article prose, screenshots or
  example images are included in this skill. Its rights notice is separate from
  this skill's MIT license.

## Data and visual meaning

- [ONS: Axes and gridlines](https://service-manual.ons.gov.uk/data-visualisation/guidance/axes-and-gridlines)
  supports baseline, scale and comparable-axis choices.
- [ONS: Using colours in charts](https://service-manual.ons.gov.uk/data-visualisation/colours/using-colours-in-charts)
  supports purposeful categorical, sequential and diverging colour use.
- [NIST: Histogram](https://www.itl.nist.gov/div898/handbook/eda/section3/histogra.htm)
  explains frequency and density normalization.
- [NIST: Scatter plot](https://www.itl.nist.gov/div898/handbook/eda/section3/scatterp.htm)
  distinguishes association from evidence of causation.
- [ArcGIS Insights: Choropleth maps](https://doc.arcgis.com/en/insights/latest/create/choropleth-maps.htm)
  documents suitable rate/ratio measures and normalization.
- [Vega-Lite: Field types](https://vega.github.io/vega-lite/docs/type.html)
  distinguishes measurement semantics from primitive storage types.
- [Vega-Lite: Error bands](https://vega.github.io/vega-lite/docs/errorband.html)
  illustrates why interval meaning/defaults must be inspected explicitly.

## Accessibility and implementation

- [W3C: Complex images](https://www.w3.org/WAI/tutorials/images/complex/)
  explains short descriptions and equivalent detailed information for charts/maps.
- [W3C: Use of color](https://www.w3.org/WAI/WCAG22/Understanding/use-of-color.html),
  [text contrast](https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html),
  [non-text contrast](https://www.w3.org/WAI/WCAG22/Understanding/non-text-contrast.html)
  and [keyboard](https://www.w3.org/WAI/WCAG22/Understanding/keyboard.html)
  support chart-specific access checks. Consult the project's actual target level.
- [W3C: Content on hover or focus](https://www.w3.org/WAI/WCAG22/Understanding/content-on-hover-or-focus.html)
  supports persistent, hoverable and dismissible additional content where applicable.
- [W3C: Dragging movements](https://www.w3.org/WAI/WCAG22/Understanding/dragging-movements.html)
  supports non-drag pointer alternatives alongside keyboard equivalents.
- [Apache ECharts: ARIA options](https://github.com/apache/echarts-doc/blob/master/en/option/component/aria.md)
  and [accessibility guidance](https://echarts.apache.org/handbook/en/best-practices/aria/)
  describe descriptions and decal patterns; verify supported options in the installed
  version. Enabling an option is not a complete accessibility evaluation.
- [Matplotlib: Backends](https://matplotlib.org/stable/users/explain/backends.html)
  describes static/vector/raster output choices.

Verify version-specific implementation details when used. Keep supplied evidence
usable offline, and report unavailable source checks rather than inventing support.
