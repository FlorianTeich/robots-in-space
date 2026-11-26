# Kooperation von Robotern in der Schwerelosigkeit

Gegeben ist eine Landeplattform eines Raumschiffes als 5 × 5-Feld. Ziel ist es, den Astronauten in der roten Raumkapsel (X) mithilfe der Roboter (A–E, wobei auch weniger Roboter gegeben sein können) zur grauen Einstiegsluke in der Mitte des Feldes zu bringen. Dabei sind folgende Regeln zu beachten:

1. Alle Figuren (also die Raumkapsel und Roboter) gleiten auf der Landeplattform dahin und können nur nach links, rechts, oben und unten bewegt werden. Diagonale Bewegungen sind nicht erlaubt.
2. Man darf eine Figur nur dann bewegen, wenn sie in ihrem Flug durch eine andere Figur gestoppt werden kann. Ohne diese Blockade würde die Figur weitergleiten und im Weltall verloren gehen.
3. Ein Flug endet immer, wenn die gleitende Figur neben der blockierenden Figur landet – diese wirkt also wie eine Bremse. Es ist nicht möglich, schon vor Erreichen der blockierenden Figur zu landen.

## Beispiel

Startaufstellung (Zeilen von oben nach unten, Spalten von links nach rechts; `·` ist ein leeres Feld und `+` die Einstiegsluke):

```text
A·X··
·····
··+··
····B
·C···
```

X kann nicht direkt nach unten zur Einstiegsluke düsen, weil er nicht stoppen und so über die Plattform hinausfliegen würde. Die Roboter können aber wie folgt kooperieren:

A düst nach rechts zu X und dann nach unten zu C. Nun düst B nach links zu A und schließlich düst X nach unten zu B und ist am Ziel.

**Lösungscode:** A-RU, B-L, X-U

## Programmieraufgabe

Es ist ein Programm zu implementieren,

- bei dem der Nutzer eine Figuren-Konstellation (X, A–E) vorgeben kann;
- das für eine gegebene Konstellation von Figuren, unter denen sich die Raumkapsel X befindet, eine Bewegungsabfolge ermittelt, durch die X die Einstiegsluke in der Mitte des Feldes erreicht. Diese Abfolge soll in Kurzschreibweise ausgegeben werden (siehe Beispiel oben) sowie schrittweise abspielbar sein. Wenn es mehrere Lösungen oder gar keine Lösung gibt, dann soll das Programm dies dem Nutzer mitteilen. Bei mehreren Lösungen reicht es, nur eine auszugeben.

Das Programm soll nutzerfreundlich und übersichtlich gestaltet sein und eine Nutzerhilfe enthalten. Wesentliche Algorithmen sind in Unterprogramme auszulagern. Alle Bezeichner sind sinnvoll und selbsterklärend zu wählen. Der Quelltext ist zu formatieren, strukturieren und gut zu kommentieren.

## Hinweis

Es gibt keine Einschränkung, wie oft sich die Figuren bewegen dürfen, solange sie die Regeln einhalten. Es ist also durchaus möglich, dass erst X fliegt, dann A mehrmals fliegt, dann wieder X usw. Es ist sinnvoll, die Regeln anhand der nachfolgenden Beispiele zunächst per Hand auszutesten.

## Beispiele für lösbare Startkonstellationen zu Testzwecken

Die Beispiele sind nach Schwierigkeitsgrad geordnet. Jede Zeile einer Darstellung entspricht einer Zeile des 5 × 5-Feldes; die mittlere Zelle `+` ist die Einstiegsluke.

### Seite 1

```text
01  ····A    02  ··A··    03  ···A·    04  A···B
    ··B··        ····B        ·B···        ···C·
    ·C+··        ·C+··        ··+··        ··+··
    ···D·        ···D·        ····C        ··D··
    ····X        ·X···        ·D··X        ·X···
```

```text
05  ···A·    06  A·X··    07  ··A··    08  A·B··
    ·B···        ·····        B····        ·C···
    ··+··        ··+··        ··+C·        ··+··
    ·····        ····B        ·····        ···X·
    ·X·C·        ·C···        ·X·D·        D····
```

```text
09  ·X·A·    10  ·····    11  ··A··    12  ·A···
    ·····        ·A···        B·X·C        ····B
    ··+··        ··+·B        ··D··        ··+··
    ·C···        ·····        ··E··        ·····
    ···D·        C·D·X        ·····        ·C··X
```

```text
13  ·A···    14  ··A·B    15  ····A    16  A·X··
    ···B·        ····B        ·B···        ·····
    C·+··        C·+··        ··+·C        ·B+·C
    ···X·        ···D·        ··D··        ·····
    ···D·        EX···        ····X        ·D···
```

```text
17  ··A·B    18  ··X··    19  ·A···    20  ·A···
    ·····        ·····        ··B··        ····B
    ·C+··        ··+··        ··+C·        C·+··
    ···D·        ·····        D····        ···X·
    E··X·        A·B·C        ··E·X        ·D···
```

### Seite 2

```text
21  ··X··    22  ·····    23  ·A···    24  ·····
    ··A··        A···B        B·+C·        ···A·
    ··B·C        ··+··        ·····        ·B+··
    D····        ···C·        ····D        ·····
    ···E·        D···X        ·X···        ·X·CD
```

```text
25  ·····    26  A·X··    27  ·A··B    28  ·A··B
    A·B·C        ····B        ·····        ·····
    ··+··        C·+··        C·+D·        ··+·C
    ·····        ···D·        ·····        D····
    ·X··D        ·····        E···X        ····X
```

```text
29  A·X·B    30  ··X··    31  A·B··    32  ·A···
    ·····        A···B        ·····        ····B
    ··+··        C·+··        ··+··        C·+··
    ·····        ·····        ·····        ·····
    C···D        ·D·E·        ····X        C·X·D
```

```text
33  A····    34  ··A·B    35  A·X·B    36  ··X··
    AB···        ·····        ··C··        A···B
    ··+·C        C·+··        ··+··        ··+··
    D····        ···D·        ·····        C···D
    ···EX        E···X        D···E        ··E··
```

```text
37  A··BC    38  ··A·B    39  A·B·C    40  ·A···
    ·····        ·····        ·····        ····B
    ··+··        C·D+·        D·+··        ··+··
    D··X·        ·····        ····X        ····D
    ·····        ·X··E        E···X        ·X···
```
