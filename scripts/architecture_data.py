"""Curated architectural views. Each edge is explicit; no inferred tier-to-tier connectivity."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
def graph(title, description, refs, nodes, edges, direction="TB"):
    # Node record: id | display label | functional group
    ns = [dict(zip(("id","label","group"), line.split("|"))) for line in nodes.strip().splitlines()]
    es = []
    for line in edges.strip().splitlines():
        ids, *parts = line.split("|")
        a,b = ids.split(">")
        es.append({"from":a,"to":b,"label":parts[0] if parts else "", "optional":len(parts)>1 and parts[1]=="dashed"})
    return dict(title=title,description=description,sources=refs,nodes=ns,edges=es,direction=direction)

A={}
A["adaptive-document-intelligence-rag"]=[
graph("Document initialization and hybrid retrieval","Indexes are built once per document session; each query is scored separately against the same chunk corpus. Dense and sparse scores are normalized independently before weighted fusion.",["docs/data-flow.md","docs/architecture.md","core/core/retriever.py","demo_turborag.py"],"""
file|PDF / DOCX / TXT|Input
parse|Format parser → text|Processing
clean|Normalize text + chunk with provenance|Processing
dense|Sentence Transformer embeddings|Processing
sparse|Unicode lexical tokenization|Processing
matrix|Normalized dense matrix|Storage
bm25|BM25 corpus index|Storage
query|Natural language query|Input
qv|Normalized query embedding|Processing
qt|Query tokens|Processing
ds|Dense similarity scores|Processing
bs|BM25 relevance scores|Processing
norm|Independent min-max normalization|Processing
fusion|Weighted fusion: dense 0.65 / lexical 0.35|Decision
top|Ranked top-20 candidates|Output
""","""
file>parse
parse>clean
clean>dense
clean>sparse
dense>matrix
sparse>bm25
query>qv
query>qt
qv>ds
matrix>ds
qt>bs
bm25>bs
ds>norm
bs>norm
norm>fusion
fusion>top
"""),
graph("Evidence selection and grounded answer generation","Cross-encoder refinement and a query-dependent evidence budget precede the external generation boundary. Empty evidence is handled without generation; confidence is a heuristic, not a calibrated probability.",["docs/data-flow.md","core/core/reranker.py","core/core/context_builder.py","llm/generator.py"],"""
query|Query|Input
top|Top-20 retrieval candidates|Input
ce|Cross-encoder rerank → top 10|Processing
gate|Quality gate|Decision
dedup|Jaccard redundancy removal|Processing
classify|Query complexity classification|Processing
select|Adaptive evidence budget / selection|Decision
context|Context + source IDs|Processing
map|Source metadata mapping|Storage
check|Non-empty evidence?|Decision
empty|Insufficient evidence response|Output
prompt|Grounded prompt|Processing
groq|Groq hosted chat completion|External
answer|Answer text + usage / latency|Output
cite|Resolve cited source IDs|Processing
conf|Heuristic confidence|Processing
cli|Answer, evidence, metrics → CLI|Output
""","""
query>ce
top>ce
ce>gate
gate>dedup
query>classify
classify>select
dedup>select
select>context
context>map
context>check
check>empty|No
check>prompt|Yes
query>prompt
prompt>groq|External request
groq>answer
empty>answer
answer>cite
map>cite
cite>conf
select>conf
answer>cli
cite>cli
conf>cli
""")]
A["controlled-order-agent"]=[
graph("Runtime authority and component boundaries","The GUI uses HTTP, not privileged tool access. Rule-based and optional LLM planners both propose structured decisions; the trusted runtime, policy and validation remain authoritative.",["docs/architecture.md","docs/low-level-design.md","docs/security.md"],"""
gui|PySide6 desktop client|Input
http|ControlledAgentApiClient|Processing
api|FastAPI routes|Processing
auth|Bearer auth + RBAC|Decision
run|ControlledOrderAgent runtime|Processing
rule|Default rule-based planner|Processing
llm|Optional OpenAI planner|External
proposal|Structured AgentDecision|Processing
policy|Independent policy + state / budget checks|Decision
validate|Tool and structured input validation|Decision
read|lookup_order · READ|Processing
approve|Human approval lifecycle|Decision
write|create_ticket · WRITE|Processing
runs|Persistent agent runs|Storage
approvals|Approval records|Storage
tickets|Tickets|Storage
audit|Audit events|Storage
""","""
gui>http
http>api
api>auth
auth>run|Authorized
run>rule|Default
run>llm|Optional|dashed
rule>proposal
llm>proposal
proposal>run|Proposal only
run>policy
policy>validate
validate>read|READ
validate>approve|WRITE request
approve>policy|Recheck
policy>write|Authorized WRITE
run>runs
approve>approvals
write>tickets
run>audit
"""),
graph("Sensitive WRITE authorization lifecycle","Write execution is not a direct planner action. Approval is bound to the execution context, rechecked, and consumed; denial or an invalid context cannot authorize a write.",["docs/architecture.md","docs/security.md","docs/low-level-design.md"],"""
start|Authenticated run with trusted state|Input
read|Validated lookup_order result|Processing
intent|Proposed create_ticket with arguments|Processing
policy|Independent policy + structured validation|Decision
pending|Persist pending approval / pause run|Storage
human|Human approval decision|Decision
recheck|Revalidate exact context + runtime state|Decision
consume|Atomically consume approval|Decision
idem|Idempotent ticket operation|Processing
ticket|Persist / return ticket|Storage
stop|Deny or fail closed · no WRITE|Output
audit|Persist state + audit trail|Storage
""","""
start>read
read>intent
intent>policy
policy>pending|Approval required
policy>stop|Blocked
pending>human
human>recheck|Approved
human>stop|Denied
recheck>consume|Valid
recheck>stop|Invalid
consume>idem|Consumed
consume>stop|Replay / invalid
idem>ticket
ticket>audit
stop>audit
pending>audit
""")]
A["persian-document-intelligence"]=[
graph("Evidence-preserving document ingestion","Content signatures drive parser selection. HTML documents with .xls filenames are supported; native binary XLS and XLSX are not. Unified records preserve original extracted text and source locations alongside normalized text; extraction is separate from canonical identity resolution.",["README.md#5-system-architecture","README.md#6-document-processing-pipeline","README.md#14-evidence-and-provenance","DECISIONS.md"],"""
files|Corpus discovery + duplicate filename check|Input
detect|Content-based format detection|Decision
pdf|PDF parser|Processing
docx|DOCX parser|Processing
txt|TXT parser|Processing
xls|HTML parser (including HTML named .xls)|Processing
parsed|ParsedDocument: text, blocks, cells, metadata|Processing
normalize|Persian normalization + source alignment|Processing
entity|Scalar / named / contextual entities|Processing
rel|Evidence-backed relationships|Processing
raw|Raw per-document JSON|Storage
manifest|Corpus manifest|Storage
errors|Diagnostics / explicit failures|Output
""","""
files>detect
detect>pdf
detect>docx
detect>txt
detect>xls
detect>errors|Unsupported · e.g. binary XLS / XLSX
pdf>parsed
docx>parsed
txt>parsed
xls>parsed
parsed>normalize
normalize>entity
entity>rel
entity>raw
rel>raw
raw>manifest
"""),
graph("Canonical identity, database and analytical read paths","The raw JSON boundary allows the database to be rebuilt independently. Entity resolution and conservative relationship mapping precede SQLite consistency checks and replacement. Dashboard exploration uses both canonical records and original evidence.",["README.md#13-entity-resolution","README.md#15-raw-json-storage","README.md#16-relational-database-architecture","README.md#18-interactive-intelligence-dashboard"],"""
raw|Validated raw JSON records|Input
manifest|Corpus manifest|Input
resolve|Cross-document entity resolution|Processing
canonical|Canonical identities / evidence mapping|Processing
relation|Resolve relationship endpoints|Processing
temp|Build temporary SQLite database|Storage
check|Foreign key + integrity validation|Decision
db|Replace published SQLite atomically|Storage
fail|Abort replacement on failure|Output
queries|Predefined relationship SQL|Processing
report|Execution / analytics reports|Output
dash|Read-only Streamlit inspection|Output
source|Original source documents|Input
""","""
raw>resolve
manifest>resolve
resolve>canonical
canonical>relation
canonical>temp
relation>temp
temp>check
check>db|Pass
check>fail|Fail
db>queries
queries>report
db>dash
raw>dash|Evidence
source>dash|Source inspection
""")]
A["med-agcnet"]=[
graph("Med-AGCNet V1 · full convolutional backbone","Default full architecture in MedAGCNet. Stages contain 1, 2, 2, 1 AGCBs with channel widths 32, 64, 128, 256. The research code also supports ablations.",["README.md","med_agcnet_research.py"],"""
x|Image tensor · configured input|Input
stem|7×7 Conv-BN-GELU · stride 2|Processing
pool|3×3 MaxPool · stride 2|Processing
s1|Stage 1 · C32 · 1 AGCB · k7|Processing
t1|3×3 stride-2 transition · C64|Processing
s2|Stage 2 · C64 · 2 AGCB · k7|Processing
t2|3×3 stride-2 transition · C128|Processing
s3|Stage 3 · C128 · 2 AGCB · k9|Processing
t3|3×3 stride-2 transition · C256|Processing
s4|Stage 4 · C256 · 1 AGCB · k9|Processing
gap|Global average pool → flatten|Processing
head|LayerNorm · dropout 0.2 · Linear|Processing
logits|Class logits|Output
""","""
x>stem
stem>pool
pool>s1
s1>t1
t1>s2
s2>t2
t2>s3
s3>t3
t3>s4
s4>gap
gap>head
head>logits
"""),
graph("Adaptive Global Context Block · V1 fusion","In V1, the gate is calculated from the original input tensor rather than branch-pair descriptors. Independent sigmoid gates weight each enabled branch; weights are not constrained to sum to one.",["med_agcnet_research.py","README.md"],"""
x|X · B×C×H×W|Input
local|DWConv 3×3 · BN · GELU|Processing
large|DWConv k×k · BN · GELU|Processing
mask|1×1 attention mask → spatial softmax|Processing
ctx|Weighted spatial context · B×C×1×1|Processing
transform|1×1 → LayerNorm → GELU → 1×1 → sigmoid|Processing
global|X × context channel weights|Processing
gapp|GAP(X) · 1×1 · GELU · 1×1|Processing
gates|Independent sigmoid gates · branch_count × C|Decision
sum|Weighted sum of branches|Processing
point|1×1 pointwise · BN · GELU|Processing
add|Add original residual X|Processing
norm|BatchNorm → output|Output
""","""
x>local
x>large
x>mask
x>ctx
mask>ctx
ctx>transform
transform>global
x>global
x>gapp
gapp>gates
local>sum
large>sum
global>sum
gates>sum
sum>point
point>add
x>add|Residual
add>norm
""")]
A["med-agcnet-v2"]=[
graph("Med-AGCNet V2 · tensor-level backbone","A13 full model uses one AGCB per stage, no V1 max-pool stem or classifier LayerNorm. Spatial resolutions follow the official 64×64 input, and optional returned weights support fusion inspection.",["models/med_agcnet_v2.py","models/agcb.py","README.md#8-neural-network-architecture"],"""
x|B×1×64×64 image tensor|Input
stem|7×7 stride-2 Conv-BN-GELU → 32×32×32|Processing
s1|AGCB 1 · 32×32×32 · k7|Processing
t1|3×3 stride-2 transition|Processing
s2|AGCB 2 · 64×16×16 · k7|Processing
t2|3×3 stride-2 transition|Processing
s3|AGCB 3 · 128×8×8 · k9|Processing
t3|3×3 stride-2 transition|Processing
s4|AGCB 4 · 256×4×4 · k9|Processing
pool|Global average pooling → 256×1×1|Processing
head|Flatten · dropout 0.2 · Linear 256→2|Processing
logits|B×2 class logits|Output
weights|Optional per-stage fusion weights|Output
""","""
x>stem
stem>s1
s1>t1
t1>s2
s2>t2
t2>s3
s3>t3
t3>s4
s4>pool
pool>head
head>logits
s1>weights|Inspection|dashed
s2>weights||dashed
s3>weights||dashed
s4>weights||dashed
"""),
graph("IA-AFG · interaction-aware adaptive feature fusion","PairwiseInteraction constructs cosine similarity, absolute difference and Hadamard product. Shared encoders and branch-specific bias produce channel-wise scores; softmax normalizes across three branches. Residual addition is outside the gate.",["models/agcb.py","models/ia_afg.py","models/pairwise_interaction.py","models/global_context.py"],"""
x|X · B×C×H×W|Input
local|Local DWConv 3×3 · BN · GELU|Processing
large|Large DWConv k×k · BN · GELU|Processing
global|Global context attention|Processing
z|Branch-wise GAP → zL, zR, zG · B×C|Processing
pair|LR, LG, RG · cosine / abs difference / product|Processing
enc|Shared Linear(2C+1 → h) + GELU|Processing
rel|Per-branch mean of incident pair encodings|Processing
concat|Concat own descriptor + relation|Processing
score|Shared Linear(C+h→h) · GELU · Linear(h→C)|Processing
bias|Learnable 3×C branch bias|Processing
softmax|Stack scores + bias → softmax over branches|Decision
fuse|Channel-wise weighted sum · B×C×H×W|Processing
out|Residual X + fused output|Output
""","""
x>local
x>large
x>global
local>z
large>z
global>z
z>pair
pair>enc
enc>rel
z>concat
rel>concat
concat>score
score>softmax
bias>softmax
softmax>fuse
local>fuse
large>fuse
global>fuse
fuse>out
x>out|Residual
""")]
A["water-network-ai-analyzer"]=[
graph("Independent statistical and physical analysis paths","Operational CSV data trains pressure surrogates. EPANET input drives an independent WNTR simulation. There is no implied automatic hydraulic revalidation of PSO settings.",["README.md#high-level-architecture","data/schema.py","data/preprocessing.py","hydraulics/wntr_runner.py"],"""
csv|Operational CSV|Input
schema|Schema inference + structural validation|Decision
split|Train / holdout split|Processing
train|Training features + targets|Processing
pre|Fit KNN imputer + IQR clip on train|Processing
xgb|XGBoost regression / multi-output|Processing
model|Fitted pressure pipelines|Storage
test|Held-out features / targets|Processing
eval|Holdout prediction + evaluation|Output
pso|Surrogate-based PSO|Processing
inp|EPANET .inp network|Input
wntr|WNTR model load / metadata|Processing
sim|EPANET hydraulic simulator|Processing
hyd|Pressure, head, demand, link flow|Output
gui|Local GUI · plots / CSV exports|Output
""","""
csv>schema
schema>split
split>train
split>test
train>pre
pre>xgb
xgb>model
model>eval
test>eval
model>pso
pso>gui|Candidate settings
eval>gui|Model metrics
inp>wntr
wntr>sim
sim>hyd
hyd>gui|Independent results
"""),
graph("Sequential surrogate optimization · PSO search loop","The objective is calculated from learned pressure predictions and soft penalties, not embedded EPANET calls. Historical bounds constrain candidates. Sequential analysis reuses the previous accepted settings for the stability term.",["optimization/pso.py","models/downstream_pressure.py","models/critical_pressure.py","README.md#surrogate-based-prv-optimization"],"""
bounds|Derive historical PRV bounds|Input
period|Period input / fixed operational features|Input
prev|Previous and reference settings|Input
init|Initialize bounded particle population|Processing
down|Downstream pressure surrogate|Processing
crit|Critical pressure surrogate (when available)|Processing
press|Candidate predicted pressures|Processing
pen|Weighted penalties: range · target · stability · reference|Decision
best|Update personal / global best|Processing
next|PSO velocity / position update + clipping|Processing
stop|Iteration / stopping condition|Decision
out|Best candidate · predicted pressures · objective breakdown|Output
seq|Next period|Processing
""","""
bounds>init
period>init
init>down
init>crit
period>down
period>crit
down>press
crit>press||dashed
press>pen
prev>pen
init>pen|Candidate settings
pen>best
best>stop
stop>next|Continue
bounds>next
next>down
next>crit||dashed
next>pen
stop>out|Finish
out>seq
seq>prev|Sequential stability
""")]
A["careerpilot-ai"]=[
graph("Local application architecture and privacy boundaries","FastAPI serves native browser UI on loopback. Resume analysis sends derived text only after explicit consent; discovery sends search terms to public feeds. SQLite holds saved workflow state, not the candidate profile or generated drafts.",["docs/architecture.md","app/main.py","app/core/security.py","app/services/candidate_extractor.py"],"""
browser|Same-origin browser dashboard|Input
security|Loopback host / origin middleware|Decision
api|FastAPI routes + Pydantic contracts|Processing
parse|Local PDF / DOCX parsing|Processing
consent|Explicit resume-analysis consent|Decision
llm|Configured external LLM provider|External
evidence|Validate profile against resume evidence|Processing
profile|Candidate profile for user review|Output
discover|Multi-source job discovery|Processing
feeds|Public job feeds · query only|External
store|Opportunity / activity / saved-search services|Processing
db|Local SQLite|Storage
draft|Deterministic draft preparation|Processing
review|User edits / manual application|Output
""","""
browser>security
security>api|Allowed
api>parse
parse>consent
consent>llm|Consent only
llm>evidence
parse>evidence|Local evidence
evidence>profile
api>discover
discover>feeds|Search terms
feeds>discover|Public listings
discover>browser
api>store
store>db
db>store
profile>draft
api>draft|Selected job
draft>review
"""),
graph("Opportunity discovery, ranking and human workflow","Normalize public results, group geographic variants, and assess technical relevance separately from review flags. User-selected opportunities and manual saved searches are persisted; applications remain human-controlled.",["app/services/multi_job_discovery.py","app/services/job_grouping.py","app/services/job_matching.py","app/services/job_watch_store.py","app/services/application_drafting.py"],"""
query|Search inputs|Input
feeds|Public source adapters|External
norm|Normalized job listings|Processing
group|Deduplicate / group geographic variants|Processing
candidate|Reviewed candidate evidence|Input
rank|Explainable deterministic relevance + flags|Processing
intel|Freshness / metadata / filters|Processing
show|Recommendations dashboard|Output
choice|Human selects opportunity|Decision
save|Saved opportunities + activity|Storage
watch|Manual saved-search comparison / seen set|Storage
draft|Evidence-aware deterministic drafts|Processing
human|Review, edit and apply manually|Output
""","""
query>feeds
feeds>norm
norm>group
group>rank
candidate>rank
rank>intel
intel>show
show>choice
choice>save|Save
choice>draft|Prepare
candidate>draft
draft>human
query>watch|User-triggered
norm>watch|Seen URLs
watch>show|Comparison
""")]
A["ai-model-performance-dashboard"]=[
graph("Power BI analytical pipeline","The dataset is synthetic monitoring history, not a live inference service. Source workbook tables are imported and shaped for semantic aggregation; the report supports investigation, not automated operational intervention.",["README.md#system-architecture","README.md#data-processing-architecture","README.md#dax-semantic-layer","README.md#dashboard-pages"],"""
workbook|Synthetic Excel monitoring workbook|Input
pq|Power Query · import / data types|Processing
model|Dimensional semantic model|Storage
dax|DAX measures and filter context|Processing
slicers|Date / model / environment selections|Input
overview|Overview · model quality and activity|Output
details|Model performance and comparative detail|Output
ops|Operational intelligence · drift / alerts|Output
investigate|Human analytical investigation|Output
""","""
workbook>pq
pq>model
model>dax
slicers>dax
dax>overview
dax>details
dax>ops
overview>investigate
details>investigate
ops>investigate
"""),
graph("Source dimensional model · fact constellation","This view documents source-level logical keys and record grain, not a claim that every PBIX relationship is active. Date relationships beyond daily performance, cardinality and filter direction require Power BI Desktop inspection. Fact tables must not be joined by grain-blind aggregation.",["README.md#dimensional-data-model","README.md#data-dictionary","README.md#known-issues"],"""
model|DimModel · PK ModelID · one row/model|Storage
date|DimDate · PK Date · one row/day|Storage
perf|FactModelPerformance · PerformanceID · model/day|Processing
pred|FactPredictions · PredictionID · prediction event|Processing
train|FactTrainingRuns · TrainingRunID · training run|Processing
alerts|FactAlerts · AlertID · alert event|Processing
metric|Grain-aware DAX aggregation|Decision
report|Filtered reports · no cross-fact double counting|Output
""","""
model>perf|ModelID
model>pred|ModelID
model>train|ModelID
model>alerts|ModelID
date>perf|Date
perf>metric
pred>metric
train>metric
alerts>metric
metric>report
""")]
A["type2-uncertainty-lab"]=[
graph("Chronological evaluation and matched fuzzy comparators","Each fold keeps selection and calibration separate from test scoring. Nine test blocks span three recorded datasets; perturbations affect inputs only.",["docs/V2_METHODOLOGY.md","docs/V2_VALIDATION.md","fuzzy_lab/field_study.py","fuzzy_lab/timeseries.py"],"""
data|Three recorded UCI series|Input
split|Chronological train / validation / calibration / test|Decision
train|Train block: lag windows and normalization|Processing
augment|Clean + Gaussian / uniform augmentation|Processing
fit|Ridge TSK and matched baseline fitting|Processing
valid|Validation: choose fixed width and causal gate|Decision
cal|Calibration: interval expansion|Processing
test|Test block: clean and controlled perturbations|Input
infer|Seven frozen comparators|Processing
score|RMSE / MAE / coverage / interval score|Output
paired|Paired differences by noise and fold|Output
""","""
data>split
split>train
train>augment
augment>fit
split>valid
fit>valid
split>cal
valid>cal
split>test
fit>infer
valid>infer
cal>infer
test>infer
infer>score
score>paired
"""),
graph("Membership envelope, type reduction and interactive evidence","Gaussian lower and upper membership bounds define an interval Type-2 footprint. GT2 alpha cuts and independent numerical checks are separate research paths.",["fuzzy_lab/model.py","fuzzy_lab/reduction.py","fuzzy_lab/gt2.py","docs/V2_API.md","docs/V2_METHODOLOGY.md"],"""
x|Normalized synthetic input|Input
width|Uncertainty width|Input
bounds|Exact Gaussian membership envelope|Processing
rules|Lower and upper rule firing|Processing
km|KM / EKM interval reduction|Processing
alpha|Convex GT2 alpha cuts|Processing
quad|Layer-cake quadrature centroid|Processing
end|Lower / upper output and midpoint|Output
oracle|Independent numerical verification|Decision
api|Local FastAPI / public Gradio explorer|Output
""","""
x>bounds
width>bounds
bounds>rules
rules>km
rules>alpha
alpha>quad
km>end
quad>end
oracle>end|Verification
end>api
""")]

if __name__=="__main__":
    (ROOT/"architecture.json").write_text(json.dumps(A,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
