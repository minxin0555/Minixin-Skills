# View recipe: prefs.properties + Session XML template

Goal: large, legible screenshots that are not "dense but unreadable". Everything here is the default for all data types; only the items marked *long-read only* change for short reads.

## 1. What did not work (do not retry)

- **`-Dsun.java2d.uiScale=2`**: IGV 2.19 `snapshot <file>.png` exports at logical pixels; HiDPI scaling does **not** increase PNG resolution. Enlarge the canvas (`IGV.Bounds`) and fonts instead.
- **`.svg` snapshots for dense long reads**: a single file can exceed 100 MB and rasterizes extremely slowly. Use `.png` for batches; produce `.svg` only when the user explicitly asks for vector output, for a few loci.
- **Batch commands to size the coverage track**: there is no batch command for coverage-track height. Use the Session XML.
- **Many tracks in one image**: each extra track squeezes the reads. Keep one core alignment track unless the user asks for more.

## 2. `prefs.properties` (pre-seeded into the isolated igvDirectory)

```properties
# Window: must be strictly smaller than the screen / Xvnc geometry (e.g. 3840x2400)
IGV.Bounds=0,0,2200,1100
# No batch port: no conflict with other IGV instances, parallel runs possible
PORT_ENABLED=false
# Legible fonts
DEFAULT_FONT_SIZE=14
SCALE_FONTS=true
FONT_SCALE_FACTOR=1.5
# Alignment display
SAM.FILTER_SECONDARY_ALIGNMENTS=true
SAM.SHOW_SOFT_CLIPPED=true
SAM.DOWNSAMPLE_READS=false
SAM.MAX_VISIBLE_RANGE=150
# Long-read only (ONT / HiFi): hide small-indel noise, keep large indels with readable bp labels
SAM.HIDE_SMALL_INDEL=true
SAM.SMALL_INDEL_BP_THRESHOLD=10
```

- `IGV.Bounds` format is `x,y,width,height`. On a desktop, it must also fit inside the physical screen.
- Short reads (Illumina): delete the two *long-read only* lines.
- Use short track names (`ONT Cov` / `ONT`, `HiFi Cov` / `HiFi`, `Illumina Cov` / `Illumina`): with `FONT_SCALE_FACTOR=1.5`, long names wrap and waste height.

## 3. Session XML template (single core alignment track)

The batch script loads this session instead of `genome` + `load`. It fixes the panel layout and track styles that batch commands cannot control.

Key choices:
- `CoverageTrack height="170"`: ~1/6 of the image — clear coverage profile while leaving room for reads.
- `AlignmentTrack displayMode="EXPANDED"`: thick, readable reads.
- `experimentType="THIRD_GEN"` (*long-read only*): long-read rendering; with the prefs above, small indels are hidden and large-indel bp counts are printed on the reads.
- `PanelLayout dividerFractions="0.04,0.95"`: three panels top to bottom — an empty data panel (4 %), the alignment panel, and the reference/feature panel squeezed into the last 5 % so the bottom has no blank space.
- Combined with `maxPanelHeight 860` in the batch script, the image shows the top ~35–42 expanded reads, while the coverage track still reflects **all** reads (no downsampling at normal loci).

```xml
<?xml version="1.0" encoding="UTF-8" standalone="no"?>
<Session genome="/abs/path/reference.fa" hasGeneTrack="false" hasSequenceTrack="true"
         locus="chr1:1000000-1002000" version="8">
    <Resources>
        <Resource path="/abs/path/sample.ont.bam" type="bam"/>
    </Resources>
    <Panel height="40" name="DataPanel" width="2000">
    </Panel>
    <Panel height="900" name="AlignmentPanel" width="2000">
        <Track attributeKey="sample.ont.bam Coverage" autoScale="true"
               clazz="org.broad.igv.sam.CoverageTrack"
               id="/abs/path/sample.ont.bam_coverage"
               name="ONT Cov" height="170" visible="true"/>
        <Track attributeKey="sample.ont.bam"
               clazz="org.broad.igv.sam.AlignmentTrack"
               id="/abs/path/sample.ont.bam"
               name="ONT" displayMode="EXPANDED" experimentType="THIRD_GEN" visible="true">
            <RenderOptions/>
        </Track>
    </Panel>
    <Panel height="60" name="FeaturePanel" width="2000">
        <Track attributeKey="Reference sequence"
               clazz="org.broad.igv.track.SequenceTrack"
               id="Reference sequence" name="Reference sequence" visible="true"/>
    </Panel>
    <PanelLayout dividerFractions="0.04,0.95"/>
</Session>
```

Adapting the template:
- `genome`: absolute path to an indexed FASTA (`.fai` beside it) or an IGV genome ID such as `hg38`.
- Track `id` must equal the resource path; the coverage track id is `<bam path>_coverage`.
- Short reads: remove `experimentType="THIRD_GEN"` (or set `OTHER`). Paired-end options are then applied from the batch script (`viewAsPairs`, `group pairOrientation`), only if they help the user's question.
- CRAM: use `type="cram"`; the reference in `genome` must be the one the CRAM was encoded against.
- If the user requests additional tracks (annotation BED/GFF, VCF, a second BAM), add `<Resource>` entries and tracks; to keep reads readable, reduce `CoverageTrack` height and/or raise `maxPanelHeight` accordingly. This is a judgement call at execution time.
- If IGV's own session writer produces slightly different attribute names in the installed version, the quickest way to align is: load the data once in IGV (or via a batch `load` run), `saveSession`, and copy the structure from the saved file while keeping the key attributes above.

## 4. Display defaults by data type

| Item | Long reads (ONT / HiFi) | Short reads (Illumina) |
| --- | --- | --- |
| `displayMode` | `EXPANDED` | `EXPANDED` |
| `experimentType` | `THIRD_GEN` | default (`OTHER`) |
| `SAM.HIDE_SMALL_INDEL` / threshold | `true` / `10` | not set |
| `SAM.SHOW_SOFT_CLIPPED` | `true` | `true` |
| `SAM.FILTER_SECONDARY_ALIGNMENTS` | `true` | `true` |
| Coverage height | `170` | `170` |
| `maxPanelHeight` | `860` | `860` |
| Optional extras | `group tag HP` for phased data | `viewAsPairs`, `group pairOrientation` |

## 5. Downsampling switch (inside the batch script)

| Locus type | Preferences before its `goto` |
| --- | --- |
| Normal depth | `SAM.DOWNSAMPLE_READS false`, `SAM.MAX_VISIBLE_RANGE 150` |
| Window > 120 kb, rDNA / collapsed repeats, loci with tens of thousands of supplementary alignments (e.g. abnormal telomeres) | `SAM.DOWNSAMPLE_READS true`, `SAM.MAX_LEVELS 40`, `SAM.MAX_VISIBLE_RANGE 600` |

Switch back to the normal values before the next normal locus. `SAM.MAX_VISIBLE_RANGE` is in **kb** and must exceed the window width, or IGV draws only coverage.
