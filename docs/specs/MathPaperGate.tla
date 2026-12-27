--------------------------- MODULE MathPaperGate ---------------------------
EXTENDS FiniteSets

\* Abstract evidence for one frozen candidate, not proof of prose equivalence.
VARIABLES passed, stage
Checks == {"corpus", "bijection", "prose", "tex", "blind", "gain", "review"}
Init == passed = {} /\ stage = "collect"
Record(c) == /\ stage = "collect"
             /\ c \notin passed
             /\ c = "gain" => "blind" \in passed
             /\ passed' = passed \cup {c}
             /\ UNCHANGED stage
Seal == /\ stage = "collect" /\ Cardinality(passed) = Cardinality(Checks)
        /\ stage' = "eligible" /\ UNCHANGED passed
Invalidate == /\ stage \in {"collect", "eligible"}
              /\ stage' = "blocked" /\ passed' = {}
Next == (\E c \in Checks : Record(c)) \/ Seal \/ Invalidate
        \/ (stage = "blocked" /\ UNCHANGED <<passed, stage>>)
EvidenceOrder == "gain" \in passed => "blind" \in passed
NoPartial == stage = "eligible" => passed = Checks
NoStale == stage = "blocked" => passed = {}
=============================================================================
