# Professional reference recipes / Fachschulreferenzen

Source: Sächsische Bäckerfachschule Dresden-Helmsdorf e.V., published by the German organic-farming portal Ökolandbau. Accessed 2027-01-02. The quantities below are the published formula, not a Doughjo experiment.

Machine-readable source records (not runner recipes): [direct](../examples/source-records/saxon-school-direct.json) and [long fermentation](../examples/source-records/saxon-school-long.json).

## Brötchen (direct, with improver) [saxon-direct]

[Original source](https://www.oekolandbau.de/bio-im-alltag/bio-rezepte/zubereitung/broetchen/)

| Ingredient / Zutat | Original | Baker's % |
|---|---:|---:|
| Wheat flour Type 550 / Weizenmehl Type 550 | 1000 g | 100 |
| Water / Wasser | 600 ml | 60 (approx.) |
| Salt / Salz | 20 g | 2 |
| Yeast / Hefe | 25 g | 2.5 |
| Margarine | 15 g | 1.5 |
| Roll improver / Brötchenbackmittel | 40 g | 4 |

Process parameters: target dough 24 °C; kneading intervals 2 + 5 min; bulk 60 min; ball rest 20 min.

Prozessparameter: Zielteigtemperatur 24 °C; zwei Knetabschnitte (2 + 5 min); Stockgare 60 min; Ballengare 20 min.

The published page does not specify yeast type, improver type, kneader model/speeds, room temperature, piece weight, final proof, scoring, oven temperature, steam or baking duration. The runnable recipe `recipes/saxon-school-direct.json` retains the formula scaled to 500 g flour and the two rest lengths, but fills gaps and adapts kneading to household equipment. Its baking parameters are hypotheses, not school facts.

Die auf 500 g Mehl skalierte Haushaltsadaption behält Rezeptur und beide Ruhezeiten bei. Knetung, Equipment und fehlende Prozesswerte sind begründete Annahmen, keine Originalvorgaben. Backmittel nach Packungsangabe prüfen und nicht eigenmächtig durch Malz ersetzen.

## Brötchen ohne Backmittel (long fermentation) [saxon-long]

[Original source](https://www.oekolandbau.de/bio-im-alltag/bio-geniessen/bio-rezepte/zubereitung/broetchen-ohne-backmittel/) · [School teaching sheet with timetable](https://www.oekolandbau.de/fileadmin/redaktion/dokumente/lehrer/0005A88AEEAD13799C196666C0A87836.0.pdf)

| Ingredient / Zutat | Original | Baker's % |
|---|---:|---:|
| Wheat flour Type 550 / Weizenmehl Type 550 | 1000 g | 100 |
| Water / Wasser | 600 g | 60 |
| Salt / Salz | 20 g | 2 |
| Yeast / Hefe | 1 g | 0.1 |
| Total / Teig | 1621 g | 162.1 |

The source specifies gentle mixing, a 20 °C dough target and 18 h bulk fermentation with two or three degassing passes. Its example timetable, expressed relative to mixing, is:

| Elapsed / Seit Ansatz | Process / Arbeitsschritt |
|---:|---|
| 0 h | Mix / Teig herstellen |
| 6 h | Degas / Ausstoßen |
| 12 h | Degas / Ausstoßen |
| 18 h | Ball rest begins / Beginn Ballengare |
| 19 h | Proof begins / Beginn Gare |
| 21 h | Bake begins / Backbeginn |

The school does not specify ambient temperature, yeast type, kneading time, piece weight, exact shaping, proof temperature or baking settings. A home plan must resolve these explicitly; 0.5 g yeast for 500 g flour requires suitable weighing precision. The 20 °C target is the dough temperature, not a stated room temperature or instruction to refrigerate.

Die 20 °C gelten für den Teig, nicht zwingend für die Raumtemperatur. Es ist keine Kühlschrankgare vorgegeben. Zeitplan, Ausstoßen, Ballengare und unbekannte Parameter vor der Freigabe mit dem Anwender klären.

**Runner status / Runner-Status:** Reference available for discussion, not yet selectable as a runnable baseline. The current manifest can only select one workflow. The long process requires independently scheduled degassing and a different proof sequence; see [doughjo#11](https://github.com/skomp/doughjo/issues/11). Never run this formula with the short workflow or invent missing source parameters.

Die Langzeitführung ist bereits als fachliche Referenz nutzbar, aber bis zur Workflow-Zuordnung pro Rezept noch nicht als ausführbarer Ausgangsplan freigegeben.

## Coaching principle / Didaktischer Grundsatz

The school reference is the anchor; the user's adapted recipe is the experiment. Choose the reference together based on product goal, available ingredients, equipment and time. Retain the source quantities and documented timings; record substitutions and new parameters in the user's version. Approve a complete plan before mixing, observe the result and change only a small number of variables for the next iteration. Neither an official source nor structural validation proves that a home adaptation has been baked successfully.
