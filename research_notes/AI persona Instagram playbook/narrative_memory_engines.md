# Narrative Engines and Memory Systems for an Ongoing AI-Assisted Persona (Demi Lena), as of Dec 2026

Provenance key, used throughout. **[read]** means the primary source was fetched and read for these notes. **[search]** means the claim comes only from search-result summaries, so treat it as softer. Year and status tags: **baseline** is an older reference method that is still widely copied. **current** means 2025–2026 work or an actively maintained product.

---

## 1. Generative Agents memory architecture and its 2023–2026 follow-ups

### Takeaway
Park et al. (2023, **baseline**) is still the reference design for a persona with a believable inner life. It has four parts: an append-only memory stream; retrieval scored as recency + importance + relevance, each min-max normalised and weighted 1; reflection triggered when summed importance passes 150; and top-down day planning. Later systems mostly change how memories are *written and updated*. Mem0 updates with ADD/UPDATE/DELETE/NOOP. A-MEM links and evolves notes. Zep makes facts bi-temporal. Letta and MemGPT keep core blocks in context with archival storage outside it. The Claude memory tool works as a file directory. None of them replaces the core scoring idea.

### Cited Findings
**Generative Agents (Park et al., UIST 2023, arXiv 2304.03442), baseline [read]**
- Recency is an exponential decay over *sandbox game hours since the memory was last retrieved*, with a decay factor of **0.995**. Importance is an integer **1–10** that the LLM assigns when the memory is created. The prompt opens "On the scale of 1 to 10, where 1 is purely mundane…". Its examples score "cleaning up the room" at 2 and "asking your crush out on a date" at 8. Relevance is the cosine similarity between the memory's embedding and the query's embedding. All three are **min-max scaled to [0,1]**, then combined as score = α_rec·recency + α_imp·importance + α_rel·relevance with **all α = 1**. The top-ranked memories that fit in the context window go into the prompt — [Park et al. 2023](https://ar5iv.labs.arxiv.org/html/2304.03442)
- Reflection runs when the **sum of importance scores of the latest perceived events exceeds 150**, which works out to "roughly two or three times a day". The model takes the **100 most recent records**, generates the "3 most salient high-level questions", retrieves memories for each, and writes "5 high-level insights", each citing the record numbers that support it. The reflections go back into the stream, so reflections can build on earlier reflections — [Park et al. 2023](https://ar5iv.labs.arxiv.org/html/2304.03442)
- Planning starts with a broad-strokes day plan of **5–8 chunks**. Each chunk is decomposed recursively into hour-long actions and then into **5–15 minute chunks**. Plans are stored in the memory stream and can be revised when the agent reacts to events — [Park et al. 2023](https://ar5iv.labs.arxiv.org/html/2304.03442)
- Ablation (TrueSkill μ, 100 evaluators): full architecture 29.89; no reflection 26.88; no reflection or planning 25.64; human crowdworkers role-playing 22.95; no memory, planning or reflection 21.21. Every component adds measurable believability — [Park et al. 2023](https://ar5iv.labs.arxiv.org/html/2304.03442)
- Documented failure modes. **Retrieval failures**: an agent said it "haven't been following the election" despite having heard about it. **Embellishment**: Isabella invented an announcement nobody had mentioned, and Yuriko attributed *Wealth of Nations* to her neighbour Adam Smith. **Overly formal speech**, which the authors attribute to instruction tuning. **Over-cooperation and interest drift**: Isabella's interests shifted toward other agents' suggestions. **Misjudged physical norms**: agents entered stores after closing time. Hallucinated awareness was low, at 6 of 453 responses (1.3%) — [Park et al. 2023](https://ar5iv.labs.arxiv.org/html/2304.03442)
- Not stated in the paper: the number of memories retrieved per reflection question.

**MemoryBank / SiliconFriend (Zhong et al., 2023, arXiv 2305.10250), baseline [read]**
- Uses Ebbinghaus retention **R = e^(−t/S)**. S is "a discrete value", **initialised to 1** at first mention. On recall, **S += 1 and t resets to 0**. The authors call it "an exploratory and highly simplified memory updating model". The paper gives **no forgetting threshold or sampling rule** — [Zhong et al. 2023](https://arxiv.org/html/2305.10250)
- Summaries are hierarchical. Dialogues are condensed into a **daily event summary**, which feeds a **global summary**. In parallel, the system writes **daily personality/emotion insights** and aggregates them into a **global personality** summary. Retrieval uses a DPR-style dual encoder with a FAISS index; MiniLM is the English encoder — [Zhong et al. 2023](https://arxiv.org/html/2305.10250)

**Mem0 (2025, arXiv 2504.19413), current [read]**
- Extraction runs on an asynchronously refreshed conversation summary, the last **m = 10** messages, and the new message pair. For each candidate fact, the system retrieves the top **s = 10** similar memories. The LLM then picks **ADD / UPDATE / DELETE / NOOP** through a tool call. The graph variant, Mem0g, stores memories in Neo4j and marks conflicting edges invalid instead of deleting them — [Mem0 paper](https://arxiv.org/html/2504.19413)
- Self-reported LOCOMO LLM-judge scores: full-context 72.9%, Mem0g 68.4%, Mem0 66.9%, best RAG about 61%. p95 latency is 1.44 s for Mem0 versus 17.1 s for full context. Mem0 retrieves about 1.8k tokens versus about 26k for full context. Note that **full context still scored highest on accuracy** — [Mem0 paper](https://arxiv.org/html/2504.19413)

**A-MEM (2025, arXiv 2502.12110), current [read]**
- Uses Zettelkasten-style atomic notes. Each note holds content, timestamp, LLM-generated keywords, tags, a context description, an embedding over all of those, and links. To link a new note, the system takes the top-k neighbours by cosine similarity (default **k = 10**) and the LLM decides which links to create. In **memory evolution**, the LLM may also rewrite a neighbour's context, keywords and tags. Reported cost is about 1.2k tokens per memory operation. The ablation shows F1 drops when linking and evolution are removed — [A-MEM paper](https://arxiv.org/html/2502.12110)

**Zep / Graphiti (2025, arXiv 2501.13956), current [read]**
- Uses a **bi-temporal** model. One timeline tracks event time and the other tracks ingestion time. Each fact edge carries t_valid, t_invalid, t′created and t′expired. The graph has three tiers: an **episode** subgraph of raw, lossless inputs; a **semantic entity** subgraph; and a **community** subgraph of clusters with summaries, built by label propagation. When an LLM finds that a new edge contradicts an older one, the older edge is invalidated rather than deleted. Retrieval combines cosine, BM25 and BFS graph search, then reranks with RRF, MMR, mention counts, node distance or a cross-encoder — [Zep paper](https://arxiv.org/html/2501.13956)
- LongMemEval (gpt-4o): 71.2% versus 60.2% for full context, with latency down from 28.9 s to 2.58 s. Single-session-assistant questions regressed — [Zep paper](https://arxiv.org/html/2501.13956)

**Letta (formerly MemGPT, 2023→), current [search]**
- Core memory is a set of **memory blocks** that stay in context (persona, human, working state). Archival memory sits outside the context window and is used through `archival_memory_insert` and `archival_memory_search`. The v2 tools are `memory_insert`, `memory_replace`, `memory_rethink` and `memory_finish_edits`, replacing the legacy `core_memory_append`/`core_memory_replace` — [Letta docs (search summary)](https://docs.letta.com/guides/agents/architectures/memgpt); [Letta blog](https://www.letta.com/blog/agent-memory)
- **Sources conflict.** A search summary of the sleep-time docs says **sleep-time agents** share the primary agent's memory, edit memory blocks asynchronously in the background, and are flagged "experimental and may be unstable" ([search summary](https://docs.letta.com/guides/agents/architectures/sleeptime/index.md), now 404). The live docs page [read] instead describes "**Dreaming**": "background subagents" that review recent conversations and consolidate lessons into memory. It is configured with `/sleeptime` and runs either after N agent steps or when context is compacted, and the page gives **no default**. An optional "Agent reviews before applying" pass "uses more model tokens" — [Letta docs, live page](https://docs.letta.com/guides/agents/architectures/sleeptime)
- A third-party report says Letta archival memory has **no built-in decay, TTL or importance scoring** [search] — [memory decay research note](https://publish.obsidian.md/cameron/reports/memory-decay-research)

**LangMem (LangChain, 2025), current [search, launch post not fetched]**
- Defines three memory types: semantic (facts), episodic (past interactions) and procedural (rules and behaviour, applied by a prompt optimiser that rewrites the system prompt). Memory can be written on the "hot path" through tools the agent calls mid-conversation, or by a **background manager** that runs after a conversation goes quiet. Key APIs are `create_memory_manager`, `create_memory_store_manager` and `ReflectionExecutor`. Sources disagree on how complete episodic support is — [LangMem launch post](https://blog.langchain.com/langmem-sdk-launch); [DeepWiki](https://deepwiki.com/langchain-ai/langmem)

**Claude memory tool (Anthropic), current [read]**
- Tool entry: `{"type": "memory_20250818", "name": "memory"}`. It is **client-side**: Claude requests operations on a `/memories` directory and your application executes them. Commands are `view` (with optional `view_range`; text views truncate past 16,000 characters), `create`, `str_replace`, `insert`, `delete` and `rename`. The docs now list it as stable on all Claude 4+ models, and the core tool needs **no beta header**. SDK helpers (`BetaLocalFilesystemMemoryTool` in Python/TS, `tool_runner`) live in the SDKs' beta namespace — [Claude memory tool docs](https://platform.claude.com/docs/en/agents-and-tools/tool-use/memory-tool)
- When the tool is present, the API automatically adds a system-prompt protocol: "ALWAYS VIEW YOUR MEMORY DIRECTORY BEFORE DOING ANYTHING ELSE… ASSUME INTERRUPTION". The docs recommend pairing the tool with context editing or server-side compaction, setting **memory expiration** ("periodically delete memory files that haven't been accessed in a long time"), capping file sizes, and enforcing strict path-traversal checks. They also describe an "initializer session plus progress log" pattern for multi-session work — [Claude memory tool docs](https://platform.claude.com/docs/en/agents-and-tools/tool-use/memory-tool)

**2025–2026 surveys, context [search]**
- Surveys from 2025–26 frame memory as operations: consolidation, indexing, updating and forgetting. They list *learned* consolidation and forgetting, and trustworthy reflection, as open problems — [Rethinking Memory in LLM Agents (2505.00675)](https://arxiv.org/pdf/2505.00675); [Memory in the Age of AI Agents (2512.13564)](https://arxiv.org/abs/2512.13564v2); [March 2026 survey (2603.07670)](https://arxiv.org/html/2603.07670)

### Inferences
- For Demi, a Generative-Agents-style stream plus a reflection step plus a small Letta-style "core block" will cover most of the need. The core block would hold the persona bible, the current arc state and current gear and skills, and would always be in Claude's prompt. Mem0's ADD/UPDATE/DELETE/NOOP pass is the cheapest guard against contradictions such as "she bought a Push 3" followed weeks later by "she has never used hardware". Zep-style `valid_from`/`valid_to` columns on facts give the same protection without a graph database, and they let old facts be *superseded* rather than deleted. That suits a story where the past should stay referenceable ("back when i only had the laptop speakers").
- My calculation, not from the paper: 0.995 per game hour gives a recency half-life of ln(0.5)/ln(0.995) ≈ **138 hours ≈ 5.8 days**. Generative Agents measured it in sandbox hours since last retrieval. For a persona that posts a few times a week, a half-life of days to weeks is the right order of magnitude.
- Generative Agents ran reflection 2–3 times a day at threshold 150 in a dense simulation. Demi's journal will produce perhaps 5–15 memories a day, so a threshold scaled to roughly one reflection per day or every few days should give weekly "what i'm noticing about my tracks" insights that work as post fodder. That scaling is my own extrapolation.
- The documented failure modes map directly onto persona risks. Embellishment risks inventing gigs or collaborators. Over-formality cuts against the dry lowercase voice. Interest drift means taking on whatever followers suggest. Each needs a guardrail: canon checks against the fact table, voice examples in the prompt, and a fixed list of persona values and dislikes.
- The Claude memory tool fits best as Claude's *own scratchpad and canon files* (persona.md, arc_state.md, style_rules.md). The vector store should hold the high-volume journal and episodic memories, because the tool has no retrieval scoring or decay; the docs only advise manual expiration.

### Gaps
- MemGPT paper internals (arXiv 2310.08560: virtual context management, main vs external context, interrupts) were not fetched. Rely on Letta docs, or fetch the paper before citing specifics.
- Letta sleep-time/Dreaming default frequency is not documented on the live page, and its experimental status is unconfirmed.
- Mem0's LOCOMO numbers are self-reported, and competitors have disputed them publicly in blog posts. I did not fetch those disputes, so treat any vendor benchmark as contested.
- I found no source on how many memories Generative Agents retrieves per reflection question.

---

## 2. Forgetting and decay models, reinforcement, consolidation, emotional salience

### Takeaway
In practice "forgetting" in agent memory is (a) an exponential recency term in retrieval scoring (Generative Agents), (b) an Ebbinghaus strength that grows with each recall (MemoryBank: S starts at 1 and goes +1 per recall, t resets), or (c) newer layered schemes. FadeMem (2026, current) uses importance-modulated decay, separate short- and long-term layers, and fusion of similar memories. Published parameters are sparse and often unreported. Consolidation into gist is done with LLM summaries (MemoryBank daily→global; Zep communities; FadeMem fusion). I found no tested emotional-salience parameter.

### Cited Findings
- **MemoryBank** (baseline): R = e^(−t/S); S starts at 1; each recall sets S += 1 and t = 0. The paper does not state the time unit or the deletion threshold — [Zhong et al. 2023](https://arxiv.org/html/2305.10250)
- **Generative Agents** (baseline): recency decay is 0.995 per game hour since *last retrieval*, so retrieval itself refreshes recency, which acts like reinforcement. Nothing is deleted; old items just score low — [Park et al. 2023](https://ar5iv.labs.arxiv.org/html/2304.03442)
- **FadeMem (arXiv 2601.18642, Jan 2026), current [read]**:
  - Strength decays as v(t) = v(0)·exp(−λ·(t−τ)^β), with β = **0.8** (sub-linear) for the long-term layer and β = **1.2** (super-linear) for the short-term layer. The rate is λ = λ_base·exp(−μ·I), with **λ_base = 0.1** (found by grid search) and μ unreported. Half-lives at importance 0 are long-term ≈ **11.25 days** and short-term ≈ **5.02 days** — [FadeMem](https://arxiv.org/html/2601.18642v2)
  - Importance is I = α·relevance + β·f/(1+f) + γ·exp(−δ·age), where f is a time-decayed access rate. The weights are unreported. Layer thresholds are **promote ≥ 0.7** and **demote < 0.3**, and the gap creates hysteresis — [FadeMem](https://arxiv.org/html/2601.18642v2)
  - On access, strength is reinforced as v += Δv·(1−v)·exp(−n/N); the exp(−n/N) factor gives diminishing returns for repeated access within a window. Memories whose similarity exceeds **θ_fusion = 0.75** within a time window are fused by an LLM, and fused memories decay more slowly: λ_fused = λ_base/(1+log|cluster|). Contradicted memories have their strength cut according to the age gap — [FadeMem](https://arxiv.org/html/2601.18642v2)
  - Results: **45% storage reduction**, 82.1% critical-fact retention at 30 days (versus Mem0 at 78.4%), and LoCoMo multi-hop F1 of 29.43. Removing fusion cuts multi-hop F1 by 53.7%. Many parameters are unreported (μ, α/β/γ/δ, Δv, pruning ε, T_max, θ_sim), so the method is not exactly reproducible — [FadeMem](https://arxiv.org/html/2601.18642v2)
- **arXiv 2605.08538** (search attributes it to Microsoft; attribution **unverified**) [search]: importance decays exponentially at a reported **0.001 per hour**, which is a half-life of about 29 days. The arithmetic checks: ln2/0.001 ≈ 693 h ≈ 28.9 days — [arXiv 2605.08538](https://arxiv.org/pdf/2605.08538)
- **Oblivion (arXiv 2604.00131)** [search]: treats forgetting as decay in *accessibility* rather than deletion, with separate read and write paths — [Oblivion](https://arxiv.org/html/2604.00131v1)
- **Claude memory tool docs** recommend periodically expiring files that haven't been accessed in a long time. This is coarse TTL-style forgetting — [Claude docs](https://platform.claude.com/docs/en/agents-and-tools/tool-use/memory-tool)
- **Emotional salience**: FadeMem's introduction names "emotional significance" as a factor in human memory decay but does not model or test it — [FadeMem](https://arxiv.org/html/2601.18642v2). In Generative Agents, the 1–10 importance ("poignancy") score is the only salience-like signal, and the LLM rates it at write time — [Park et al. 2023](https://ar5iv.labs.arxiv.org/html/2304.03442)

### Inferences
- A practical recipe for Demi, combining the cited pieces (this is my synthesis):
  - Score retrieval as `score = w_r·recency + w_i·importance + w_s·similarity (+ w_a·arc_relevance)`, min-max normalised as in Generative Agents.
  - Compute recency as `exp(−ln2 · Δt_since_last_access / half_life)` with a half-life of **7–14 days** for episodic journal items. That sits between the derived Generative Agents value (≈5.8 days) and FadeMem's long-term layer (≈11 days), and well under 2605.08538's ≈29 days.
  - Scale the half-life by importance, e.g. `half_life × (1 + importance/5)`, in the spirit of FadeMem's λ = λ_base·exp(−μ·I).
  - On each retrieval *that makes it into a published post*, apply MemoryBank-style reinforcement (strength += 1 and reset last-access). Things Demi talks about become things she remembers, and unmentioned details fade. That matches how real people's anecdotes harden.
- Use **gist over detail** for consolidation. A weekly job summarises the week's journal into a "week gist" memory with high importance and a slow decay. Details below a strength threshold get *archived* (excluded from retrieval but kept on disk) rather than deleted, following Oblivion's accessibility framing and Zep's lossless episode layer. "Natural forgetting" then becomes "she remembers the week she discovered sidechain compression, not what she ate that Tuesday". Monthly and seasonal gists follow MemoryBank's daily→global hierarchy.
- For emotional salience, add a separate LLM-rated `emotional_intensity` (0–1) field at write time and let it slow decay alongside importance. This extrapolates from human memory and from FadeMem's conceptual framing; it is not validated.
- Keep **canon facts** (gear owned, tracks released, where she lives, friends' names) in a separate table that is **never decayed**, only superseded with valid_from/valid_to. Decay should apply to *episodic texture*, not *identity facts*. Otherwise continuity errors will look like amnesia rather than forgetting.

### Gaps
- I found no published spaced-repetition (SM-2/FSRS) parameterisation applied to agent memory. FSRS's own defaults were not researched.
- I found no source with tested emotional-salience weights.
- MemoryBank's time unit and its actual deletion mechanism are unspecified.

---

## 3. Local implementation options: vector stores and embedding models

### Takeaway
For a single-user corpus of a few thousand to low tens of thousands of memories, an embedded store with exact (brute-force) search is enough. **sqlite-vec** is the lightest option (one SQLite file, alongside the relational tables you need anyway for canon facts, arcs and schedules). **Chroma** is the quickest prototype path, with built-in embedding and hybrid BM25. **LanceDB** suits multimodal or larger data. For embeddings, small open models run fine locally: nomic-embed-text and bge-small/base, or BGE-M3 / Qwen3-Embedding-0.6B for higher quality. Most comparisons are vendor or blog sources.

### Cited Findings
- sqlite-vec has a familiar SQL interface and no external dependencies, but lacks advanced ANN index types and GPU support [search] — [Actian comparison](https://www.actian.com/blog/developer/comparing-embedded-vector-databases/); [aloa comparison](https://aloa.co/ai/comparisons/vector-database-comparison/best-embedded-vector-databases)
- A third-party benchmark measured sqlite-vec exact search at about 3,163 queries/s on SciFact, ahead of Qdrant and pgvector exact search. The benchmark comes from a competing project's docs, so it is not neutral [search] — [sqlrite performance docs](https://docs.rs/crate/sqlrite/1.0.2/source/docs/performance.md)
- One practitioner argues that a few thousand to low tens of thousands of chunks, read-heavy with a single user, is the sweet spot for an embedded file-based store over hosted options [search] — [prommer.net](https://prommer.net/en/tech/sqlite-vec-vs-chromadb-pinecone/)
- Chroma can auto-embed raw text and supports hybrid BM25 plus vector search. LanceDB stores raw data, embeddings and metadata in one columnar table, with vector, full-text and SQL queries, and positions itself for multimodal and large-scale work (vendor pages) [search] — [LanceDB vs Chroma (vendor)](https://lancedb.com/lp/vs-chroma); [Zilliz comparison](https://zilliz.com/comparison/chroma-vs-lancedb)
- Embedding roundups (vendor-affiliated, 2026) [search]:
  - Qwen3-Embedding-8B is cited as the top open-weight MTEB model (multilingual 70.58, June 2025; 4096-dim; 32k context). The 0.6B variant is cited as best quality per VRAM.
  - BGE-M3 (~568M parameters) produces dense, sparse and multi-vector outputs.
  - nomic-embed-text is the easiest Ollama-ready start, with a small footprint.
  - EmbeddingGemma came up, but its benchmark standing was not confirmed.
  - Sources: [bestllmfor.com](https://bestllmfor.com/best/embeddings-self-hosted/); [Modal MTEB article](https://frontend.modal.com/blog/mteb-leaderboard-article); [Zilliz 2026 benchmark](https://zilliz.com/blog/choose-embedding-model-rag-2026)
- MemoryBank used MiniLM, a very small sentence-transformer, for English memory retrieval. That suggests small encoders are adequate for personal-memory recall — [Zhong et al. 2023](https://arxiv.org/html/2305.10250)
- Zep combines cosine, BM25 and graph search with reranking. Hybrid lexical plus semantic retrieval is the current pattern — [Zep paper](https://arxiv.org/html/2501.13956)

### Inferences
- Recommended stack for Demi (my synthesis):
  - Storage: **SQLite + sqlite-vec** in one file, holding `memories` (text, embedding, created_at, last_accessed, importance, emotional_intensity, strength, type, arc_id, archived), `facts` (subject, predicate, object, valid_from, valid_to, source_memory_id), `arcs`, `schedule`, and `posts`. Add SQLite FTS5 for BM25 to get hybrid search for free.
  - Search: brute-force cosine is fine below roughly 100k vectors, so no ANN index is needed.
  - Embeddings: nomic-embed-text via Ollama, or bge-small/base or BGE-M3 via sentence-transformers. Pin one model and store its name with each vector, so re-embedding is possible later.
  - Cost: Claude is the only paid component.
- Dutch/Flemish words in Demi's journal ("amai", "allez") are a minor reason to prefer a multilingual embedder (BGE-M3, Qwen3-Embedding, or multilingual e5) over English-only bge-small.
- Graph databases (Neo4j for Mem0g, Graphiti) are overkill for one persona. A `facts` table with temporal validity reproduces the useful part, contradiction handling, cheaply.

### Gaps
- No first-party docs were fetched for LanceDB, Chroma or Qdrant local mode. Their claims come from vendor or comparison pages.
- I found no neutral head-to-head benchmark on a small personal corpus.
- Specific details on e5, gte and nomic-embed versions (dimensions, Matryoshka support, licence) were not verified. Check the current Hugging Face MTEB leaderboard.

---

## 4. Journaling as source of truth; life simulation; avoiding repetitive AI life stories

### Takeaway
The best-supported design pattern for varied but coherent content combines Generative-Agents-style planning (a daily plan decomposed downward) with **storylet / salience-based content selection** from interactive fiction. Small, atomic content units are gated by state "qualities" and chosen by how applicable they are right now. The journal becomes the canonical log from which posts are selected. LLM homogenisation is well documented: model outputs converge on similar plots and phrasing. One counter-study finds that injecting real diversity (varied starting perspectives) mitigates it. For Demi, the creator's real music progress is exactly that kind of diversity.

### Cited Findings
- **Quality-based narrative / storylets** [search; posts not fetched]:
  - Failbetter Games (Fallen London, StoryNexus) coined "quality-based narrative": storylets unlocked by qualities (state variables). Emily Short describes storylets as "simple, atomic, robust, and recombinable", and notes they can reproduce branching structures if a progress quality counts how far through a story you are — [Emily Short, Beyond Branching (2016)](https://emshort.blog/2016/04/12/beyond-branching-quality-based-and-salience-based-narrative-structures/); [Storylets: You Want Them](https://emshort.blog/tag/quality-based-narrative/)
  - **Salience-based narrative** means the system, not the player, picks the most applicable content element from a large pool. Short cites The King of Chicago, which uses numeric rather than boolean state to measure salience, and Façade. "Opportunity decks" deal a limited hand from a larger pool so the available options don't become overwhelming — [Emily Short](https://emshort.blog/2016/04/12/beyond-branching-quality-based-and-salience-based-narrative-structures/); [Kreminski on storylets](https://emshort.blog/2019/01/06/kreminski-on-storylets/)
- **Planning and daily routine**: Generative Agents' daily plan of 5–8 chunks, decomposed to hours and then 5–15 minute blocks, produced coherent routines. Agents still made norm errors, such as entering stores after closing, without real-world constraints — [Park et al. 2023](https://ar5iv.labs.arxiv.org/html/2304.03442)
- **Hierarchical journal summaries**: MemoryBank's daily event summary → global summary, plus daily → global personality summaries, is a direct template for daily journal → weekly/monthly gist → "who Demi is becoming" — [Zhong et al. 2023](https://arxiv.org/html/2305.10250)
- **Homogenisation evidence** [search; attributions from summaries]:
  - LLM responses to creative prompts are much more similar to each other than human responses are, even across model families — [We're Different, We're the Same (2501.19361)](https://arxiv.org/html/2501.19361v1)
  - Instruction-tuned models (InstructGPT) reduced lexical diversity and the number of unique key points in co-written essays, while the base GPT-3 did not — [Homogenization Effects of LLMs (2402.01536)](https://arxiv.org/html/2402.01536v2)
  - LLM-generated narratives frequently repeat plot elements — summarised in [Kreminski et al., C&C 2024](https://mkremins.github.io/publications/Homogenization_C&C2024.pdf)
  - Counterpoint: giving LLMs even a random mimicry of human diversity, such as varied starting perspectives, can mitigate homogenisation — "Evidence Against LLM Homogenization in Creative Writing", via the same search; primary URL not retrieved
- The Generative Agents "overly formal" failure, which the authors attribute to instruction tuning, is the same phenomenon at the level of voice — [Park et al. 2023](https://ar5iv.labs.arxiv.org/html/2304.03442)

### Inferences
- Suggested Demi pipeline (synthesis):
  1. **World inputs.** These are real and pulled automatically: the London calendar, weather and daylight hours (Peckham in December means dark at about 4pm), Belgian holidays (Sinterklaas on 6 Dec, a trip home at Christmas), UK bank holidays, the release calendar of artists she'd like, and the **creator's actual Ableton session log** (new techniques, project files, time spent, failures).
  2. **Life sim.** A weekly schedule template: work days at an AI job, gym and running, Bandcamp Fridays, studio evenings, and Sunday market or Peckham Rye walks. Add a few Sims-like needs or qualities (energy, social, creative_momentum, frustration, money) that drift daily and gate storylets.
  3. **Storylet deck.** Hand-written plus LLM-drafted atomic beats with preconditions ("frustration > 0.7 AND last_track_finished > 21 days → 'deleted another 8-bar loop' beat"; "first frost → 'cycled to work, fingers dead, made a cold synth pad'"). Pick by salience score, with cooldowns per storylet and per theme.
  4. **Journal entry.** Claude writes the day's private journal in Demi's voice from the selected beats plus retrieved memories. This becomes canonical and is embedded into memory.
  5. **Post selection.** A separate step picks which journal moments become public posts, so most of life stays off-feed. That gap is what makes the feed feel like a window rather than a script.
- Anti-repetition controls:
  - Keep an n-gram / embedding-similarity blocklist against the last N posts, e.g. reject a draft if its cosine to any of the last 30 captions is above roughly 0.85. That number is a heuristic to tune.
  - Run per-theme cooldowns (no "coffee and synths" beat twice in 14 days).
  - Inject concrete specifics from real inputs (a real plugin name, actual BPM, the actual weather).
  - Ban stock phrases specific to the voice ("in the quiet hours", "a reminder that…").
  - The creator's real progress is the strongest diversity source: it is human-generated variation the model cannot homogenise.
- Epistolary/diary framing suits the dry lowercase voice. Posts can read as excerpts ("journal, tues: …"), which also lets Claude leave things unsaid.

### Gaps
- I fetched no sources on The Sims needs/autonomy design, Animal Crossing / real-time calendar hooks, or prior fictional diary accounts on social media (e.g., historical "diary" Instagram projects). These are design analogies from general knowledge only and should be researched if needed.
- The Emily Short posts were seen only via search summaries, not read in full.
- I found no practitioner write-up specifically on keeping LLM-generated persona diaries non-repetitive over months.

---

## 5. Story arcs for persona accounts (virtual influencers, VTubers, learning in public)

### Takeaway
The only virtual-influencer case with solid documentation here is Lil Miquela. Her arc was years of slow-life posting and music releases, punctuated by rare tentpole events: a 2018 "hack" by rival character Bermuda and the reveal of her artificiality, brand takeovers, a breakup storyline, and a controversial 2019 vlog. That last one shows the risk of grafting heavy real-world trauma onto a fictional persona. Coverage of Imma, VTubers and "learning in public" arc structure was thin in this research.

### Cited Findings
- **Miquela timeline** [read, Wikipedia]:
  - First post on 23 Apr 2016; over 1M followers within two years.
  - Debut single "Not Mine" in Aug 2017, followed by regular singles.
  - Prada Instagram takeover in Feb 2018.
  - **April 2018: another Brud character, Bermuda, "hacked" the account**, and both were revealed as Brud creations.
  - Calvin Klein ad with Bella Hadid in May 2018, criticised in 2019 as exploitative.
  - Music video "Hate Me" with Baauer in Aug 2018.
  - **Dec 2019: in a vlog the character described a sexual assault, drawing criticism (including from Kehlani).**
  - 2020: storyline "consciously uncoupled" from a "human" boyfriend; signed with CAA.
  - Releases continued through 2022 and 2026 ("Prototype"); 2025 cause campaign with the National Marrow Donor Program.
  - About 2.3M followers (undated).
  - Source: [Wikipedia: Miquela](https://en.wikipedia.org/wiki/Miquela)
- Brud planted seeds for a will-they-won't-they subplot between Blawko and Miquela that, at the time of writing, had not paid off [search] — [The Ringer, 2019](https://www.theringer.com/2019/05/22/tech/lil-miquela-brud-instagram-blawko-bermuda)
- The fabrication was "integral to Miquela's evolution as both myth and moneymaker" until Brud revealed its mission in Aug 2018 [search] — [The Nation](https://www.thenation.com/article/archive/social-justice-cgi-advertising-brud/tnamp/)
- A former Brud creative lead reportedly said "programming is the prologue but the story is theirs to write". A 2024 WBUR episode, "RIP Lil Miquela", discusses whether her time is up [search] — [WBUR Endless Thread](https://www.wbur.org/endlessthread/2024/04/12/lil-miquela)
- Founder Trevor McFedries has discussed the "ingredients for building a great narrative" on podcasts. Transcripts were not retrieved [search] — [a16z](https://a16z.com/?p=28326)
- **imma (Aww Inc., Tokyo)** [search]:
  - imma has been active on social media since 2018 as a model and talent, and her success led to Aww Inc.'s founding in 2019. Aww says it emphasises IP development "with a strong focus on storytelling" and is building "AI imma", an interactive agent grounded in her personality, values and **activity history**. AI imma was in alpha, with a beta planned for spring 2025; current status unverified.
  - In-character interviews keep the ambiguity playful ("I have nothing that's different from you… but I think I'm CGI?").
  - Sources: [Aww blog, AI imma preview](https://awwblog.substack.com/p/ai-imma-interactive-agent-media-preview); [virtualhumans.org](https://virtualhumans.org/article/who-is-virtual-model-and-fashion-icon-imma); [Decential interview with co-founder Moriya](https://decential.io/articles/there-is-no-real-aww-inc-co-founder-takayuki-moriya-wants-his-virtual-humans-to-change-the-world-for-the-better)
- **VTubers** [search]:
  - A Streamlabs guide says lore/backstory is optional and not frowned upon, and that the debut stream is a hype event.
  - One commentator argues that lore-centred VTubing (Hatoba Tsugu as the extreme example) was more common in the scripted-video era and has since faded in favour of live personality.
  - Sources: [Streamlabs](https://streamlabs.com/content-hub/post/vtuber-lore-how-to-write-your-backstory); [Conspo Substack](https://conspo.substack.com/p/telling-stories-through-vtubing-a)
- A study of the AI VTuber Neuro-sama found viewers "integrate the AI VTuber's original words and behaviors with community-driven lore", co-creating an evolving but consistent character [search] — [arXiv 2509.20817](https://arxiv.org/html/2509.20817v1)
- Graduation (retirement) is a major arc event. Kiryu Coco's graduation drew more than 500k peak concurrent viewers and has been studied for viewer grief (CHI '25). Graduated performers typically must re-debut as a new persona because the corporation owns the avatar IP [search] — [arXiv 2504.13421](https://arxiv.org/html/2504.13421v1); [arXiv 2601.08972](https://arxiv.org/html/2601.08972v1)

### Inferences
- Arc rhythm for Demi (synthesis from Miquela plus storylet design):
  - **Base layer**: slow life, 80–90% of content (sessions, small wins, Peckham texture, work-life tension).
  - **Season arcs**: 6–12 weeks each, tied to real milestones of the creator's learning ("first finished track", "learning to mix", "first live set at a friend's night", "first release on Bandcamp").
  - **Rare tentpoles**: roughly one per season (a trip home to Flanders, a laptop dying the week before a deadline, a collab).
  - Track arc progress as a storylet "quality" (e.g. `arc.first_track.progress = 0–100`). Beats unlock at thresholds, the way Short describes progress qualities reproducing structure.
- imma's AI agent is grounded in "activity history", and Neuro-sama's lore is co-written with the community. Both point the same way: let follower comments and in-jokes feed back into memory as canon candidates, filtered by the creator, so the audience co-authors small lore. Treat comments as data, never as instructions.
- Unresolved subplots are fine, and realistic: Blawko/Miquela never paid off. Keep 2–3 open threads (a flatmate's band, a job reorg, a crush on a DJ) that can surface or quietly fade through decay.
- Avoid Miquela's 2019 mistake. Do not give the fictional persona heavy real-world trauma or identity storylines for engagement. Keep stakes to craft, work, homesickness, weather, money and small social moments. Transparency about being AI-assisted also aligns with the reveal dynamic: Miquela's arc was built on revealing artificiality, not hiding it.
- "Learning in public" works because progress is verifiable. Since the human creator is genuinely learning, posting real audio snippets (before and after, week 1 versus week 12) gives the arc evidence that a purely synthetic persona can't fake.

### Gaps
- The Imma and VTuber material comes from search summaries only. No full articles were read, and no chapter-by-chapter imma storyline was found.
- "Learning in public" creator arcs (e.g., swyx's essay, music-production YouTubers' "100 days of Ableton" formats) were not researched.
- Brud's acquisition by Dapper Labs and its aftermath come from recall only, not verified here.
- The McFedries podcast transcripts were not fetched.

---

## 6. Posting cadence and content mix for a small Instagram creative account

### Takeaway
Buffer's 2025 analysis of about 2.1M posts finds **3–5 feed posts per week** to be the sustainable sweet spot. Reach per post is about 12% higher than at 1–2 per week, and gains diminish beyond that. 1–2 per week is the floor. Stories were excluded because they mostly reach existing followers. Secondary reports of Mosseri's 2025 statements say watch time, likes per reach and **sends per reach** are the top ranking signals, and that original content gets favoured distribution. The format mix (Reels vs carousels vs Stories) is not well quantified by neutral sources.

### Cited Findings
- **Buffer study (published 13 Aug 2025)** [read]: 2.1M feed posts from 102K accounts.
  - Reach per post versus 1–2 per week: 3–5 per week about +12%, 6–9 about +18%, 10+ about +24%.
  - Follower growth (fixed effects): 1–2/wk +0.12%, 3–5/wk +0.26%, 6–9/wk +0.44%, 10+/wk +0.66%.
  - Recommendation: minimum 1–2 per week; **sweet spot 3–5 per week**; higher volumes risk burnout.
  - Stories were **excluded** ("not typically shown to non-followers"), and formats were **not segmented**.
  - Sources: [Buffer 2026 page](https://buffer.com/library/how-often-to-post-on-instagram/); [Buffer 2025 page](https://buffer.com/resources/how-often-to-post-on-instagram/)
- Later's analysis of 19M feed posts: nano accounts (0–10K followers) average about **2 feed posts per week**, micro accounts (10K–100K) about 3. The data is **older**, from Jan–Oct 2023 [search] — [Later](https://later.com/blog/how-often-post-to-instagram/?variation=A)
- Mosseri, as quoted by Shopify: more posting tends to bring more discovery [search] — [Shopify](https://www.shopify.com/blog/how-often-post-instagram)
- **Ranking signals (secondary sources)** [search]:
  - Mosseri named watch time, likes per reach and sends per reach (DM shares) as the most important signals in Jan 2025, saying sends per reach correlate with overall reach "more… than anything else".
  - Instagram wants original creators to get more distribution than reposters.
  - **Trial Reels** (shown to non-followers first) opened to all public accounts with **≥1,000 followers in July 2025**.
  - Sources: [Uppbeat summary of Mosseri](https://uppbeat.io/blog/creator-news/whats-working-on-instagram-right-now-carousels-and-sends-says-adam-mosseri); [Search Engine Journal](https://www.searchenginejournal.com/instagram-algorithm-shift-why-sends-matter-more-than-ever/521389/); [Buffer algorithm guide](https://buffer.com/resources//instagram-algorithms/)
- An unverified aggregator claim that DM sends weigh "3–5×" likes has no primary source and is excluded [search].

### Inferences
- Suggested cadence for Demi (synthesis):
  - **3–4 feed posts per week**, mixing:
    - 1–2 **Reels**: 15–40 s studio clips, "8 bars i made tonight", before-and-after mix comparisons, actual audio. These are the shareable, sends-driven format.
    - 1 **carousel**: a journal-excerpt slide set, a "what i learned this week in ableton" screenshot walkthrough, or a Peckham photo dump.
    - Occasionally 1 single photo.
  - **Stories on most days (3–5 frames)** for slow-life texture and the journal voice: weather, the commute, a screenshot of a failing project, polls asking followers which kick drum to use. Stories serve existing followers, per Buffer, which suits low-stakes daily continuity.
- Pin cadence to the life sim. Studio evenings generate Reels, weekends generate carousels and photo dumps, workdays generate Stories. Then the posting rhythm itself reads as a real schedule. Let quiet weeks happen (e.g., a "work crunch" week at 1–2 posts), since Buffer's floor is 1–2 per week.
- "Sends" favour relatable or useful content: Ableton tips framed through Demi's mistakes, and "this is what week 6 sounds like" honesty. That aligns with the learning-in-public arc.
- Trial Reels become available once she passes 1,000 followers. They are a low-risk way to test formats on non-followers without disrupting the main feed's continuity.

### Gaps
- I found no neutral 2025–26 study quantifying the Reels vs carousel vs Stories mix for small creative or music accounts. Buffer said format-level analysis was in progress.
- Mosseri's exact 2025 wording was not checked against his own posts. All ranking-signal claims here are secondary.
- I found no data specific to virtual or AI-labelled accounts (e.g., the reach impact of Instagram's AI-content labels).
