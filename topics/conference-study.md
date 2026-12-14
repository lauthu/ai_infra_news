# AI infrastructure conference study

Reviewed December 14, 2026 with GPT-6.3 Astra Ultra. The [online guide](https://lauthu.github.io/ai_infra_news/study/) includes complete reading lists. Each comparison links to the source notes below. Measurements come from the authors. The suggested experiments have not been run.

| Primary topic | Papers | Presentations only | Abstracts only |
|---|---:|---:|---:|
| [LLM Serving](#llm-serving) | 215 | 1 | 30 |
| [KV Cache](#kv-cache) | 107 | 0 | 7 |
| [GPU Kernel](#gpu-kernel) | 72 | 1 | 22 |
| [Collective Communication](#collective-communication) | 38 | 0 | 16 |
| [Distributed Training](#distributed-training) | 97 | 0 | 11 |
| [Other Systems](#other-systems) | 72 | 0 | 36 |
| [Adjacent Research](#adjacent-research) | 40 | 0 | 1 |
| **Total** | **641** | **2** | **123** |

The catalog includes workshops, short papers, tutorials and reproducibility reports. A conference edition is a bibliographic label. The evidence links identify which manuscript, presentation or abstract was reviewed. See [method and limitations](../README.md#conference-study).

## LLM Serving

**How should a serving team batch and route prompts during bursts to meet both first-token and streaming deadlines, and when does speculative decoding still help?**

Start by separating queueing time, prefill execution and the gaps between generated tokens on the same request trace. If long prefills coincide with streaming stalls, limit how much prompt work runs alongside each decode. If one replica queues while others idle, check prefix routing. Before separating phases, measure cache transfer time and utilization in each pool. Evaluate speculation at the batch sizes the service actually reaches, including the cost of rejected drafts.

### Cumulative deadlines and token gaps

Check whether delivering one token early gives the scheduler more time for the next. QoServe calculates interactive deadlines from arrival, includes every active decode in each iteration and fits prompt chunks into the smallest remaining slack using predicted batch time. For a percentile limit on individual token gaps, consider MuxWise. It reserves enough GPU multiprocessors for decoding using the worst slowdown observed in the relevant profiling range. Prefill receives the remaining capacity and shares the key-value cache. On eight 80 GB A100s serving Llama-70B with Tool&Agent requests, Poisson arrivals and a 100 ms limit on 99th-percentile token gaps, MuxWise achieved 3.06 times the goodput of SGLang with chunked prefill. Its contention estimate protects decoding alone, so check first-token misses separately.

- [QoServe: Breaking the Silos of LLM Inference Serving](../sources/2026-12/study-98026a7415ec6d5b03d941ce.md) · ASPLOS 2026
- [Towards High-Goodput LLM Serving with Prefill-decode Multiplexing](../sources/2026-12/study-0faac772eec9e2c4caa5cfe5.md) · ASPLOS 2026

### Batch composition by inference phase

Group requests by the length that determines work in each phase. LAPS separates short prompts that read cached history from compute-intensive prefills using a profiled crossover. It groups similar short prompts, limits waiting by predicted batch fill time and deadline slack, and processes long prompts in fixed chunks. AlignedServe groups decodes by current prefix length because attention reads the accumulated history. Each surviving request adds one token per iteration, preserving length differences. On eight H100s serving FP16 OPT-2.7B with 95% short requests, AlignedServe achieved 1.32 times vLLM’s decoding throughput. With starvation prevention disabled, maximum time to first token reached about 30 seconds. Allow mixed batches when the waiting pool cannot supply enough requests of similar length.

- [PLA-Serve: A Prefill-Length-Aware LLM Serving System](../sources/2026-12/study-4d444a0399df2d4fe436210c.md) · MLSys 2026
- [AlignedServe: Orchestrating Prefix-aware Batching to Build a High-throughput and Computing-efficient LLM Serving System](../sources/2026-12/study-5cc3c1e1cffac4c7d9ccc5b8.md) · SIGMOD 2026

### Prefix reuse under uneven load

A cached prefix saves prefill work only after the request reaches the front of its queue. DualMap assigns each prefix two candidate replicas and favors the better cache match until pending prompt tokens predict a first-token deadline miss. It then favors the lighter queue. On eight Ascend 910B3 processors serving Qwen2.5-14B on Conversation, deadline-aware routing with rebalancing disabled reduced 90th-percentile time to first token by 18.5% versus DualMap-min-ttft. Repeated identical prompts can saturate both candidates. For persistent hotspots, consider Preble’s broader placement strategy. It tracks prefix locations and reuse across replicas, then replicates a popular prefix when redirecting traffic fails and average queueing time doubles. Long generations reduce the benefit of avoiding prefill.

- [DualMap: Enabling Both Cache Affinity and Load Balancing for Distributed LLM Serving](../sources/2026-12/study-f65ccf6870898fe62a695eab.md) · ICLR 2026
- [Preble: Efficient Distributed Prompt Scheduling for LLM Serving](../sources/2026-12/study-5ab2db2e6c3da424968ea9da.md) · ICLR 2025

### Cache pressure and request admission

When recent output lengths represent incoming traffic, LightLLM’s Past-Future scheduler can estimate how many requests fit before their caches finish growing. It samples remaining lengths conditional on progress and checks projected occupancy peaks immediately before completions release memory. On one 80 GB A100 serving Llama-2 7B Chat on decode-heavy Distribution-1, Past-Future with 5% reserved memory evicted 3.37% of requests versus 24.08% for an aggressive 95% watermark. A workload shift can invalidate those estimates. If cache capacity still restricts batching and the CPU has spare bandwidth, NEO keeps selected requests’ complete caches and decoding attention together on the host. At intermediate loads, larger batches and unnecessary transfers can increase request latency before shorter queues offset their cost.

- [Past-Future Scheduler for LLM Serving under SLA Guarantees](../sources/2026-12/study-02a3f31f2c34ce43514921b9.md) · ASPLOS 2025
- [NEO: Saving GPU Memory Crisis with CPU Offloading for Online LLM Inference](../sources/2026-12/study-a990e615a1901773727d0e3f.md) · MLSys 2025

### When to separate prefill and decode

Before dedicating GPUs to each phase, estimate whether both pools can stay busy and whether cache transfers fit the latency budget. ThunderServe includes transfer costs in placement and routing decisions. At 5 Gbps it kept cache transfers within instances and routed pipeline communication between them. EcoServe avoids cache movement by staggering prefill windows across instances. Its admission rule uses mean decode slack, which can conceal individual requests close to their deadlines. ASU-Perf illustrates the risk of a fixed split for reasoning workloads. On two RTX 4090s running DeepSeek-R1-Distill-Qwen-7B on MATH-500 in vLLM, one worker per phase left prefill largely idle. Throughput fell from 492.7 tokens per second with colocation to 323.2, and workload runtime rose from 321 to 477 seconds.

- [ThunderServe: High-performance and Cost-efficient LLM Serving in Cloud Environments](../sources/2026-12/study-47e0eefa019cc5d7138d0821.md) · MLSys 2025
- [Efficient LLM Serving on Commodity GPU Clusters with Data-Reduced Cross-Instance Orchestration](../sources/2026-12/study-f97e1677cda67cf2627cecdb.md) · OSDI 2026
- [Reasoning Language Model Inference Serving Unveiled: An Empirical Study](../sources/2026-12/study-1835af328d5906b1d701387f.md) · ICLR 2026

### Accepted prefixes and drafting cost

When early rejections waste otherwise accurate predictions, SpecDiff-2 trains a parallel diffusion drafter to match complete prefixes. Its objective multiplies draft probabilities for successive tokens sampled from the verifier, so an unlikely first token discounts later matches. When draft computation dominates, PRISM specializes one module for the first position and another for subsequent positions, activating only one per step. Measure both proposal and verification time under the intended sampling policy. On greedy GSM8K decoding with LLaMA-3-8B in SGLang at batch size one on an 80 GB H800, PRISM accepted fewer tokens per verification than standard speculation with LLaMA-3.1-1B, 5.51 versus 5.75, yet generated 369.40 versus 271.18 tokens per second. At temperature one, standard speculation led by 250.34 to 241.16 tokens per second.

- [SpecDiff-2: Scaling Diffusion Drafter Alignment For Faster Speculative Decoding](../sources/2026-12/study-3f50ca112496c145664924f7.md) · MLSys 2026
- [PRISM: Parametrically Refactor Inference for Speculative Decoding Draft Models](../sources/2026-12/study-4535ec79ceedd8abd6bcbb61.md) · MLSys 2026

### Speculation as concurrency changes

Profile verification at several active batch sizes. On one 80 GB H100 serving Llama3.1-8B-Instruct on GSM8K, EAGLE’s throughput advantage over ordinary vLLM decoding fell from 1.73 times at batch size one to 1.21 times at 128. Replicated prompts kept those batches steady, and both sizes still benefited. ReSpec handles changing concurrency in reinforcement learning rollouts by running the actor alone when speculation would reduce throughput and adjusting draft length and branching as responses finish. For long reasoning requests dominated by cache reads, SparseSpec uses full verification scores to select cache entries for subsequent drafts and mixes drafting with verification across requests. Selection relies on locally stable attention. Shorter outputs can enable batches large enough to saturate computation, outweighing the saved cache reads.

- [Speculative Decoding: Performance or Illusion?](../sources/2026-12/study-cf8ccec0a249c16565f3ada8.md) · MLSys 2026
- [ReSpec: Towards Optimizing Speculative Decoding in Reinforcement Learning Systems](../sources/2026-12/study-108b4983d10090dcb0b01d83.md) · MLSys 2026
- [Accelerating Large-Scale Reasoning Model Inference with Sparse Self-Speculative Decoding](../sources/2026-12/study-61eb34710d3d845802d364aa.md) · MLSys 2026

### What to measure

Replay identical timestamped conversations on the same GPUs at light, moderate and burst loads, preserving shared prefixes and turn order. Fix target weights, greedy decoding, output caps and initial cache contents. Starting with continuous batching and fixed prefill chunks, vary chunk scheduling, routing and phase placement one at a time. Within each layout compare ordinary decoding, fixed speculation and batch-adaptive speculation. Measure the highest arrival rate at which 99% of requests deliver a first token within two seconds and every subsequent token within 100 ms of its predecessor. Count rejections and timeouts as misses. Record queueing, cache traffic, accepted prefix lengths and output mismatches by request length.

[Read all LLM Serving notes](https://lauthu.github.io/ai_infra_news/study/llm-serving/)

## KV Cache

**When a long-context service misses token latency targets, how should engineers choose between changing cache placement, prefetching entries and accepting approximate attention?**

Start with an uncompressed cache and measure prefill time, transfer stalls and decoding time separately. Verify that the model and preceding tokens still match before counting a prefix hit. If memory limits concurrency, test paging and offloading at a fixed batch size before increasing load. If transfers dominate, measure how much computation can overlap them. Set a quality threshold for later questions before reducing precision or discarding history.

### Prefix validity across models

With causal attention, Stream2LLM keeps the longest unchanged token prefix and recomputes everything after the first edit. ELORA adds a second check for LoRA serving. It matches the adapter before the prefix and evicts leaves first so resident prefixes stay connected to their adapter. Use these checks when exact reuse is required. DroidSpeak allows approximate sharing between fine-tuned variants of a common foundation model. It profiles each pair, transfers prefix embeddings at a chosen layer boundary and recomputes a contiguous range while fetching the remaining layers’ keys and values. Across eight pairs on two nodes with eight A100s each and 200 Gbps InfiniBand, prefill including transfers was 1.7 to 3.1 times as fast as full vLLM prefill. Domain shifts can invalidate the recomputation profile.

- [Stream2LLM: Overlap Context Streaming and Prefill for Reduced Time-to-First-Token](../sources/2026-12/study-14501caa84c5d3411503adc4.md) · MLSys 2026
- [ELORA: Efficient LoRA and KV Cache Management for Multi-LoRA LLM Serving](../sources/2026-12/study-952c90ab991e76609e103f72.md) · HPCA 2026
- [DroidSpeak: KV Cache Sharing Across Fine-tuned Model Variants](../sources/2026-12/study-8e1d4ef4426b7f6fc65a7fbd.md) · NSDI 2026

### Paging and shared prefix reads

Choose vAttention when incremental allocation must accommodate conventional attention kernels. It reserves contiguous virtual space per request and maps physical pages as contexts grow. Single-token decoding lets a background thread prepare the next mapping one iteration ahead. On two NVLink-connected 80 GB A100s, Yi-34B prefill at 192K tokens took 136.9 seconds versus 170.7 with paged FlashAttention-2. Decode throughput was similar. For parallel continuations that repeatedly read a common prefix, FlashInfer builds separate indices over the existing cache. Large query tiles reuse shared keys and values, while smaller tiles limit fragmentation on private suffixes. Retaining each partial output’s log-sum-exp scale preserves full softmax weighting when combining chunks. Small continuation groups offer little reuse.

- [vAttention: Dynamic Memory Management for Serving LLMs without PagedAttention](../sources/2026-12/study-1dcd6b4a5910ed6cb3972f12.md) · ASPLOS 2025
- [FlashInfer: Efficient and Customizable Attention Engine for LLM Inference Serving](../sources/2026-12/study-e274261df59963fc61c9da61.md) · MLSys 2025

### Where decoding attention runs

DirectKV suits a fast host link when histories outgrow GPU memory. It streams pinned host tiles once per decoding step, overlapping reads with GPU attention. SGLang was slightly faster when the cache fit on the GPU. With spare CPU bandwidth, NEO keeps decoding attention beside each offloaded history and exchanges new queries, keys, values and attention outputs. Its scheduler defers CPU requests that would stall the GPU. Weaver uses a lightly loaded GPU for attention. On Azure-Conv with Llama-3-8B and four NVLink-connected 40 GB A100s, Weaver raised maximum throughput for the busy model from 15 requests per second with dedicated vLLM to 22. The trace excluded sequences over 2,048 tokens. Under heavy load, the quieter model incurred another 3 to 5 ms per output token on average.

- [No Buffer, No Bottleneck: Efficient Zero-Copy KV Cache Offloading for Long-Context LLMs](../sources/2026-12/study-ac1c9a459ba059d1098e2085.md) · OSDI 2026
- [NEO: Saving GPU Memory Crisis with CPU Offloading for Online LLM Inference](../sources/2026-12/study-a990e615a1901773727d0e3f.md) · MLSys 2025
- [Weaver: Efficient Multi-LLM Serving with Attention Offloading](../sources/2026-12/study-0a037233627ec20b778c17cf.md) · USENIX ATC 2025

### Exact prefetch and approximate selection

ECHO preserves a natively sparse model’s exact top-k selection. It keeps indexer keys on the GPU and predicts a score threshold to start fetching latent entries from host memory during decoding. Once ranking finishes, it retrieves every missing selection. Prediction errors can waste bandwidth or expose transfer stalls. On eight 96 GB H20s running 4-bit DeepSeek-V3.2-Exp with precomputed caches, ECHO reached up to 2.15 times SGLang’s generation throughput for 318 simultaneous InfiniteBench requests with 80K to 100K input tokens and 256 output tokens. Enabling decoding prefetch alone added up to 4% in a separate ablation. Choose PQCache when approximate selection is acceptable. Its centroid scores determine which original pairs attention sees, so ranking errors can omit relevant evidence.

- [ECHO: Efficient KV Cache Offloading with Lossless Prefetching for Serving Native Sparse Attention LLMs](../sources/2026-12/study-a3b76db8b6d9815a14490baf.md) · OSDI 2026
- [PQCache: Product Quantization-based KVCache for Long Context LLM Inference](../sources/2026-12/study-961f709a1e58a1784c23dad7.md) · SIGMOD 2025

### Compression during and between requests

Consider kvtc when idle conversation histories strain host capacity. It transforms and quantizes cache entries between turns, then applies lossless DEFLATE. Restoration still carries the earlier quantization error. On two 80 GB H100s serving FP8 Llama 3.3 70B with 62K to 66K initial tokens per client and no pauses between turns, kvtc at its 16× setting reduced time to first token from 136.6 seconds with uncompressed LMCache to 5.6 seconds at twelve clients. At ten clients, latency increased from 3.4 to 4.5 seconds. For active decoding, NSNQuant normalizes vectors to share a Gaussian codebook and retains incomplete 64-token groups in full precision. Its faster decoding steps must recover additional prefill costs, making output length important to the decision.

- [KV Cache Transform Coding for Compact Storage in LLM Inference](../sources/2026-12/study-7ac3599516cc4ed48181cd70.md) · ICLR 2026
- [NSNQuant: A Double Normalization Approach for Calibration-Free Low-Bit Vector Quantization of KV Cache](../sources/2026-12/study-2e5972a60f1051aba7611225.md) · NeurIPS 2025

### Retention before future questions arrive

For documents shared across unrelated questions, evaluate compression before revealing any questions. KVzip simulates document reconstruction and ranks each cached pair by its peak attention, allowing a single strong interaction to influence retention. On one 80 GB A100 with Qwen2.5-7B, SQuAD accuracy at 30% retention reached 94.37% for KVzip versus 32.15% for SnapKV when neither saw the questions. Budget for the scoring pass. On Llama-3.1-8B at 124K tokens, scoring alone cost roughly twice a standard prefill. When storage permits, RocketKV-MT keeps the full history and repeats filtering each turn. Ordinary RocketKV permanently prunes the prompt first, leaving subsequent page selection unable to recover discarded evidence. At 1,024 tokens per group, multi-turn SCBench scores were 44.3 for RocketKV-MT, 26.6 for RocketKV and 49.9 for Full-KV.

- [KVzip: Query-Agnostic KV Cache Compression with Context Reconstruction](../sources/2026-12/study-f132e745135b005adac15e0f.md) · NeurIPS 2025
- [RocketKV: Accelerating Long-Context LLM Inference via Two-Stage KV Cache Compression](../sources/2026-12/study-4eb32cfe5f2ae0fbbad672f2.md) · ICML 2025
- [SCBench: A KV Cache-Centric Analysis of Long-Context Methods](../sources/2026-12/study-c538e384d5ad27f7213953cf.md) · ICLR 2025

### Routing popular prefixes under load

Track pending prefill tokens alongside prefix hits when several replicas can serve a request. DualMap maps each prefix key to two replicas and favors the better cache match until queued work threatens the first-token deadline. Lengthening popular keys distributes diverging prompts, but identical prompts can saturate both candidates. On Conversation with Qwen2.5-14B and eight Ascend 910B3 processors, deadline-aware routing reduced 90th-percentile time to first token by 18.5% against DualMap-min-ttft with rebalancing disabled. For persistent congestion around a shared prefix, Preble tracks cache locations globally and replicates the prefix when redirection proves insufficient and average queueing time doubles. Give reuse less weight for long generations, where prefill savings account for less of the request.

- [DualMap: Enabling Both Cache Affinity and Load Balancing for Distributed LLM Serving](../sources/2026-12/study-f65ccf6870898fe62a695eab.md) · ICLR 2026
- [Preble: Efficient Distributed Prompt Scheduling for LLM Serving](../sources/2026-12/study-5ab2db2e6c3da424968ea9da.md) · ICLR 2025

### What to measure

Replay identical timestamped sessions with cold and warm prefixes, arrival bursts, prompt edits and follow-up questions about different passages. Within each model comparison, fix hardware, weights, sampling seeds, memory limits and link bandwidth. Use full prefill with an uncompressed cache and native attention as the reference. Toggle prefetch alone and verify identical selected indices. Evaluate cross-model sharing against the receiver’s own prefill. Compare fixed batches and output lengths first, then sweep arrival rates with natural stopping. Record peak memory, transferred bytes, output lengths, per-question accuracy and 95th-percentile first-token and inter-token delays. Select the highest sustainable request rate meeting both latency targets and a preset quality floor.

[Read all KV Cache notes](https://lauthu.github.io/ai_infra_news/study/kv-cache/)

## GPU Kernel

**When does eliminating a memory round trip justify fusing GPU operators, and when should each phase keep its own specialized kernel?**

Start by timing the full workload without probes. Find the phase that limits throughput or sets tail latency, then identify the reads and writes a different schedule could remove. Estimate how many registers and how much shared memory the new schedule needs while its tiles are live. Compare it with separate kernels at the same batch size. Include compilation and conversion costs at the expected reuse count, and set numerical tolerances before timing.

### Locating a stall

Use Weaver when a slow request might reflect late host submission, a dependency or interference during execution. Its annotated graph helps distinguish these cases, although concurrent activity alone cannot establish interference. For stalls inside a pipeline, KPerfIR timestamps both sides of a wait barrier. In Triton FlashAttention-3, this exposed a delayed value load. Signaling earlier required a preload before the loop. Reserve Neutrino’s instruction probes for questions about which threads accessed particular addresses. On an A100, block scheduling probes added 0.04% to PyTorch softmax latency, while memory tracing multiplied latency by 13.16. Both measurements exclude host setup and trace export. Recheck proposed fixes without probes because reassembly can alter instruction order.

- [Weaver: Diagnosing Extra Kernel and Synchronization Interference in GPU Workloads](../sources/2026-12/study-002e168da69fd41d0a55b6a7.md) · SIGCOMM 2026
- [KPerfIR: Towards a Open and Compiler-centric Ecosystem for GPU Kernel Performance Tooling on Modern AI Workloads](../sources/2026-12/study-7af9b400a22ada01c571f4d4.md) · OSDI 2025
- [Neutrino: Fine-grained GPU Kernel Profiling via Programmable Probing](../sources/2026-12/study-a22a0ffda706fd5266ed6377.md) · OSDI 2025

### Reusing shared prefixes

For parallel continuations of one prompt, FlashInfer uses large query tiles to reuse cached keys and values across branches and smaller tiles to limit padding on private suffixes. Few continuations offer insufficient reuse. For branching prefix trees, FastTree weighs the padding from grouping adjacent contexts against the cost of writing and reducing more partial outputs. Both retain log-sum-exp values so each partial result receives its correct softmax weight. FastTree reports a 4.2× average attention kernel speedup over FlashInfer. Across four prefix-sharing benchmarks on one H100, end-to-end throughput relative to SGLang with FlashInfer reached 1.6× for Llama-2-7B and 1.9× for Mistral-7B. Fixed batches of 128 requests generating 256 tokens each amortized grouping costs, leaving frequent request turnover untested.

- [FlashInfer: Efficient and Customizable Attention Engine for LLM Inference Serving](../sources/2026-12/study-e274261df59963fc61c9da61.md) · MLSys 2025
- [FastTree: Optimizing Attention Kernel and Runtime for Tree-Structured LLM Inference](../sources/2026-12/study-ce11342e600301c43ff0b8fe.md) · MLSys 2025

### Register budgets and occupancy

Decide whether to spend scarce registers on operand reuse or pipeline overlap. VQ-LLM caches the hottest codebook entries in registers and limits shared memory use to preserve occupancy. When softmax limits attention, FlashAttention-4 alternates two query tiles so Tensor Cores multiply one while separate warps compute softmax on the other. On a B200 SXM6, its default causal BF16 forward kernel took 2.847 ms versus 4.446 ms with one query stage for a single 32,768-token sequence with 16 heads of dimension 128. Evaluating exponentials with polynomials can cause register spills. Twill models live values, cross-warp transfers and blocking waits, yet one apparently feasible Blackwell backward schedule still spilled after compilation. Check actual register allocation and occupancy for each tile configuration.

- [VQ-LLM: High-performance Code Generation for Vector Quantization Augmented LLM Inference](../sources/2026-12/study-28edcae3985a9d826a1bec81.md) · HPCA 2025
- [FlashAttention-4: Algorithm and Kernel Pipelining Co-Design for Asymmetric Hardware Scaling](../sources/2026-12/study-22c3471e49ab4a6cb83b957c.md) · MLSys 2026
- [Optimal Software Pipelining and Warp Specialization for Tensor Core GPUs](../sources/2026-12/study-094ced268f1cb739a046c4d0.md) · OSDI 2026

### Fusion and arithmetic specialization

Test fusion independently of Tensor Core specialization. In MFEM’s FP64 tsunami solver, fusing two operator applications halves traffic for precomputed quadrature data. Factoring each three-dimensional contraction into three matrix products lets threads share input fragments within a warp. At 540 million degrees of freedom on one GH200, the original kernel processed 18.73 billion degrees of freedom per second. Fusion alone reached 24.04, Tensor Cores alone 25.27 and both together 36.15. Irregular dimensions can leave arithmetic slots unused, and the complete precomputation lacks a matched speedup. ZipServ illustrates why the fusion decision can change by phase. It reconstructs BF16 weights in registers during bandwidth-intensive decoding and uses separate decompression and multiplication kernels during compute-intensive prefill.

- [Accelerating High-Order Finite Element Simulations at Extreme Scale with FP64 Tensor Cores](../sources/2026-12/study-8c1a6db01b39debf7db267df.md) · ISC High Performance 2026
- [ZipServ: Fast and Memory-Efficient LLM Inference with Hardware-Aware Lossless Compression](../sources/2026-12/study-31a57935c3995406ccd994c4.md) · ASPLOS 2026

### Compilation cost and reuse

For short jobs with several kernels, consider batching compilation while preserving independent launch configurations. CUDA Code-General submits a query’s kernels together to NVRTC, then launches them sequentially so joins finish building before probing. Combining execution through cooperative groups would require every block to be resident simultaneously. When argument values and launch bounds recur, Proteus specializes them and caches the resulting binaries. On an AMD MI250X, mean WSM5 application time fell from 9.10 seconds with ahead-of-time compilation to 3.62 seconds with a cold Proteus cache and 3.25 seconds warm. Cold compilation instead slowed SW4CK on V100 from 53.20 to 57.22 seconds. Many distinct argument values also risk accumulating unused binaries because Proteus lacks eviction.

- [Into the CUDA Multiverse of Runtime Compilation: Exploring Kernel Fusion Strategies for GPU Database Systems](../sources/2026-12/study-adfefbc4aac67d6e42581a2e.md) · VLDB 2026
- [Proteus: Portable Runtime Optimization of GPU Kernel Execution with Just-in-Time Compilation](../sources/2026-12/study-1288fcf6fa14abd0b340a14c.md) · CGO 2025

### Sparse layouts and conversion costs

Choose a sparse layout using both the distribution of nonzeros and the number of times the coordinates will recur. SparseX ranks libraries by preprocessing cost plus execution time across invocations and sends short jobs directly to cuBLAS. Its uniform sparsity assumption missed Sputnik’s extra cache hits on a diagonal pattern. Insum groups point cloud contributions by kernel offset to reuse weight matrices, pads groups to fixed bounds and fuses gathers and scatter-adds around dense arithmetic. On a 24 GB RTX 3090, its FP16 conferenceRoom convolution with 128 channels took 0.47 ms versus 1.05 ms for SparseTIR. Insum’s format conversion alone took 0.55 ms. Measure conversion on changing inputs and account separately for its 9.9 seconds of compilation and 4.9 seconds of autotuning.

- [SparseX: Synergizing GPU Libraries for Sparse Matrix Multiplication on Heterogeneous Processors](../sources/2026-12/study-df569e39eb2819af407a3f43.md) · CGO 2026
- [Insum: Sparse GPU Kernels Simplified and Optimized with Indirect Einsums](../sources/2026-12/study-d0deb381b2c4fe6a859e34dc.md) · ASPLOS 2026

### Precision and softmax correctness

Choose precision according to the operation’s sensitivity and the permitted task-level error. SageAttention subtracts the mean key vector, shifting every logit for a query equally and preserving softmax probabilities before rounding. It computes online softmax in full precision and uses INT8 for both matrix products in layers where output cosine similarity to full precision exceeds 99.8% on calibration inputs. Other layers retain FP16 for the second matrix product. BitDecoding distributes cache slices across warps, which must combine row maxima to normalize scores correctly. On one A100 with Llama-3.1-8B-Instruct at 32K tokens, its INT4 cache achieved 2.98× FP16 cache throughput with average LongBench scores of 48.16 versus 48.25. INT2 reached 4.25× throughput but scored 47.38. Unreported batch sizes prevent either throughput ratio from establishing fixed-batch latency gains.

- [SageAttention: Accurate 8-Bit Attention for Plug-and-play Inference Acceleration](../sources/2026-12/study-906c83d9a869b586d997c548.md) · ICLR 2025
- [BitDecoding: Unlocking Tensor Cores for Long-Context LLMs with Low-Bit KV Cache](../sources/2026-12/study-388c5cfe3750915221fee9bd.md) · HPCA 2026

### What to measure

On one 80 GB H100, compare FlashInfer and FastTree in SGLang using Llama-2-7B with identical FP16 weights and prefill. Replay the same 128 requests per pair, each with 4,096 input tokens and 256 generated tokens. Vary shared prefix length across 0, 1,024 and 3,072 tokens. Repeat with staggered arrivals to expose grouping costs. Check attention outputs on identical inputs against an FP32 reference using preset tolerances. Profile memory traffic, occupancy and spills separately. Alternate run order across ten uninstrumented repetitions and report cold setup time, warm kernel latency, end-to-end throughput and 99th-percentile inter-token latency.

[Read all GPU Kernel notes](https://lauthu.github.io/ai_infra_news/study/gpu-kernel/)

## Collective Communication

**When a collective delays the next GPU kernel, how should you decide whether to change transfer routes, redistribute model shards or reserve more GPU resources for computation?**

Start with the first computation that waits for a collective. Trace when each rank produces its input, when transfers make progress and when the consumer can run. Late inputs point toward placement or workload imbalance. If inputs arrive together, check which links saturate and whether communication kernels slow concurrent work. Choose a scheduling method whose planning cost fits the lifetime of the traffic pattern. Judge it by elapsed time at fixed work and quality.

### Topology and forwarding constraints

Choose SyCCL when groups have equivalent connectivity and similar traffic demands. For AllGather, it remaps broadcast routes across sources and splits chunks across complementary routes. Its simulator allows immediate forwarding once a chunk arrives and the outgoing link becomes free. Degraded links or uneven expert traffic undermine this symmetry. HeteCCL accommodates asymmetric links by defining a step as the time one chunk needs to cross the bottleneck link. Faster links carry multiple chunks per step, but GPUs can forward only chunks they held at the start. On two V100 servers with four and eight GPUs, HeteCCL achieved 1.1 to 2.3 times NCCL’s AllGather bandwidth across 4 MB to 2 GB buffers with one-chunk partitioning. Short messages may fail to amortize pipeline startup.

- [SyCCL: Exploiting Symmetry for Efficient Collective Communication Scheduling](../sources/2026-12/study-084b6f850f57a1feacfc5068.md) · SIGCOMM 2025
- [HeteCCL: Synthesizing Near-Optimal Collective Communication Schedules for Heterogeneous GPU Clusters](../sources/2026-12/study-ba4891507618558b01c35a9a.md) · NSDI 2026

### Schedule synthesis and adaptation time

Estimate how long a schedule will remain useful before committing to a search. SyCCL solves each equivalent class of transfers once, although early pruning can discard faster schedules. HeteCCL verifies resource constraints and rebuilds only the suffix starting at the earliest violation. The available results give no elapsed synthesis times for either system. For recurring collectives, AutoCCL spreads tuning across actual training iterations and synchronizes configuration changes across ranks. Broader placement searches can become expensive as hardware diversity grows. In one zone with 256 GPUs per type, Sailor’s planning time rose from 6.2 to 4,900 seconds when the number of GPU types increased from two to three. Include planning time when evaluating adaptation to changing availability.

- [SyCCL: Exploiting Symmetry for Efficient Collective Communication Scheduling](../sources/2026-12/study-084b6f850f57a1feacfc5068.md) · SIGCOMM 2025
- [HeteCCL: Synthesizing Near-Optimal Collective Communication Schedules for Heterogeneous GPU Clusters](../sources/2026-12/study-ba4891507618558b01c35a9a.md) · NSDI 2026
- [AutoCCL: Automated Collective Communication Tuning for Accelerating Distributed and Parallel DNN Training](../sources/2026-12/study-ec5e7fb79e4f8feaf7545531.md) · NSDI 2025
- [Sailor: Automating Distributed Training over Dynamic, Heterogeneous, and Geo-distributed Clusters](../sources/2026-12/study-68ebe42e18505401addef363.md) · SOSP 2025

### Unequal GPU speed and memory capacity

Use HexiScale when unequal processing speeds call for different layer assignments and tensor parallel degrees. Adjacent stages with different tensor parallel degrees exchange activations through designated leaders. For gradient synchronization, larger shards are divided to match the smallest shard so workers combine corresponding parameter slices. When fast GPUs lack memory for their assigned layers, consider Zorse. It runs every microbatch through a group of layers before advancing, limiting each layer to two AllGathers per iteration while moving inactive state to host memory. On four H100s and sixteen A100s training Llama 65B with 4,096-token sequences and a global batch of one million tokens, Zorse reported 5,239 TFLOP/s versus 2,049 for HexiScale. Zorse requires sufficient host memory and transfer bandwidth. Its standard planner cannot accommodate a layer whose computation exceeds one GPU’s memory capacity.

- [HexiScale: Facilitating Large Language Model Training over Heterogeneous Hardware](../sources/2026-12/study-372f1f9da6a71c77b18d80a7.md) · MLSys 2026
- [Zorse: Optimizing LLM Training Efficiency on Heterogeneous GPU Clusters](../sources/2026-12/study-01f4aa94eeba10cbe4e6a472.md) · MLSys 2026

### Skewed traffic and spare network capacity

When token counts reveal demand before an expert exchange, FAST redistributes surplus traffic among local GPUs and schedules server pairs through successive one-to-one matchings. Virtual transfers equalize demand totals without consuming network capacity. These matchings prevent simultaneous senders within the scheduled exchange from overwhelming a receiver. FuseLink suits workloads where spare adapter capacity emerges during execution. Receiver credits advertise idle adapters, and FuseLink remaps network buffers to physical memory on a GPU directly attached to the selected adapter. Ordinary buffer writes then traverse NVLink without a separate copy. For four OPT-30B serving instances per server on eight Hopper GPUs with eight 400 Gb/s adapters, FuseLink reduced median first-token latency from 174.46 to 122.61 ms against NCCL with PXN and static binding. Frequent route changes can incur remapping costs of approximately 95–193 µs each, and balanced ring AllReduce leaves little capacity to borrow.

- [FAST: An Efficient Scheduler for All-to-All GPU Communication](../sources/2026-12/study-733b641d48f659d6e12bba61.md) · NSDI 2026
- [Enabling Efficient GPU Communication over Multiple NICs with FuseLink](../sources/2026-12/study-f0aafcc17839502bb79ac4fd.md) · OSDI 2025

### Compute overlap and GPU resource contention

Check how much independent computation survives partitioning. ResCCL pipelines transfers across microbatches, preserving producer dependencies and sharing thread blocks only between connections with disjoint active intervals. For expert-designed AllReduce on 32 A100 GPUs, ResCCL ran up to 8.3% slower than MSCCL below 16 MB because short transfers offer less opportunity to amortize startup. TokenWeave partitions inference reductions at token boundaries so each GPU can normalize complete embeddings before AllGather. It retains fusion without splitting small batches. Full overlap slowed Mixtral-8x22B at 1K and 2K tokens because routing left smaller, memory-bound computations. On Meta’s MTIA 300 accelerators, HCCL uses dedicated message engines for dispatch and near-memory units for reductions. Routing-dependent message sizes can expose metadata transfer and control-core scheduling costs excluded from the reported bandwidth measurements.

- [ResCCL: Resource-Efficient Scheduling for Collective Communication](../sources/2026-12/study-45acfbb5cad0c92317d1a5c9.md) · SIGCOMM 2025
- [TokenWeave: Efficient Compute-Communication Overlap for Distributed LLM Inference](../sources/2026-12/study-6daf27b0a9ca34c299e3709a.md) · MLSys 2026
- [HCCL: Collective Communication for Meta Training and Inference Accelerators](../sources/2026-12/study-2b13778410ebf88bf04ac2a8.md) · SC 2026

### Sparse reductions and changing density

Choose an aggregation strategy according to how nonzero positions overlap across workers. Zen profiles early iterations to choose between hierarchical aggregation and balanced parallelism. In balanced parallelism, a shared hash directs every occurrence of an index to the same server, distributing clustered indices across aggregators. Disjoint server index sets keep the combined return bitmap to one bit per parameter. SpCCL handles increasing density within ReduceScatter by accumulating into dense buffers and reconsidering compression before each send using separate local and remote thresholds. It reassesses compression again before AllGather. On sixteen 40 GB Perlmutter A100 GPUs with 2,048 MiB buffers at 95% sparsity, SpCCL’s Pici AllReduce ran 1.33 times as fast as its coordinate encoding, which also lost to dense communication. Correlated nonzero positions can invalidate SpCCL’s density forecast.

- [ZEN: Empowering Distributed Training with Sparsity-driven Data Synchronization](../sources/2026-12/study-9f5534ad3ccc16c22da22faa.md) · OSDI 2025
- [SpCCL: A Sparsity-Aware Collective Communication Library for GPU Platforms](../sources/2026-12/study-5425a9b07d82a846acadd9a6.md) · SC 2026

### Stalls, deadlocks and incomplete reductions

Use Mycroft when collective completion times conceal the original stall. Its preparation, submission and acknowledgment counters help distinguish slow GPU processing from network delays, although uneven exchanges can resemble faults. When independent collectives launch in different orders, DFCCL bounds polling and saves unfinished work while retaining exclusive access to its connectors. This lets another collective progress without duplicating transfers. OptiReduce addresses delayed contributions when training can tolerate omissions. Rotating shard owners average available contributions under communication deadlines. On eight V100 GPUs with 25 Gbps networking and background contention, GPT-2 reached 98% SST-2 accuracy in 97 minutes with OptiReduce versus 135 with NCCL Tree, dropping 0.18% of gradient entries. Its larger synthetic experiments leave training convergence unresolved.

- [Mycroft: Tracing Dependencies in Collective Communication Towards Reliable LLM Training](../sources/2026-12/study-65724b9d556790078c58b6fa.md) · SOSP 2025
- [Comprehensive Deadlock Prevention for GPU Collective Communication](../sources/2026-12/study-f38369647c59b89c218d0fc2.md) · EuroSys 2025
- [OptiReduce: Resilient and Tail-Optimal AllReduce for Distributed Deep Learning in the Cloud](../sources/2026-12/study-d70d6d2bb1ac2e88217f0d27.md) · NSDI 2025

### What to measure

On one mixed GPU cluster, run paired trials against the current NCCL setup from identical checkpoints and batches. Keep precision, optimizer and global batch fixed. Change either placement or collective scheduling per trial. Replay balanced and skewed expert routing, then repeat each case with a delay on one rank. Time collectives alone and during training. Record per-rank readiness, concurrent compute slowdown, median and 99th-percentile step times, and the iteration when cumulative savings first cover synthesis and tuning. Verify reductions against a reference within a preset tolerance. Evaluate lossy variants separately by elapsed time to the same validation score.

[Read all Collective Communication notes](https://lauthu.github.io/ai_infra_news/study/collective-communication/)

## Distributed Training

**When training falls behind, should you change the parallel layout, reschedule work or relax synchronization to reach a validation target sooner while preserving correct recovery?**

Start by tracing a complete optimizer step at a fixed global batch size. Follow the last dependency to finish and compare ranks across batches. Persistent delays on the same link warrant a placement review. Delays that follow long documents suggest redistributing work. Track processed tokens, accepted updates and elapsed time to a common validation target. Include checkpoint stalls and replay in that time, and verify restored training state separately from validation quality.

### Layer placement on heterogeneous GPUs

Choose HexiScale when neighboring stages need different tensor parallel degrees to exploit local links. Stage leaders exchange activations and broadcast them locally. Across replicas, HexiScale splits larger gradient shards so each reduction covers matching parameter slices. If faster GPUs cannot hold their proportional share of layers, consider Zorse. It runs all microbatches through each ministage before advancing, limiting each layer to two parameter gathers per iteration. In the Zorse study, Llama 65B training on four H100s and sixteen A100s with 4,096-token sequences and one million tokens per global batch achieved 5,239 TFLOP/s with Zorse versus 2,049 with HexiScale. Zorse depends on adequate host memory and transfer bandwidth. Its standard planner requires each layer’s computation to fit on one GPU.

- [HexiScale: Facilitating Large Language Model Training over Heterogeneous Hardware](../sources/2026-12/study-372f1f9da6a71c77b18d80a7.md) · MLSys 2026
- [Zorse: Optimizing LLM Training Efficiency on Heterogeneous GPU Clusters](../sources/2026-12/study-01f4aa94eeba10cbe4e6a472.md) · MLSys 2026

### Balancing long-context attention

Document boundaries restrict causal attention, so equal token counts can conceal unequal computation. For packed documents, WLB-LLM balances estimated attention costs across microbatches and assigns paired early and late chunks to context workers. Short shards waste attention tile capacity, which can favor whole-sequence sharding. On 64 H100s training a 7B model with a 128K context window, packing and delaying documents alone achieved a 1.28× speedup over Plain-4D, compared with 1.33× for the full system. The convergence comparison covered only the 550M model. Choose FlexSP when a few long sequences force shorter ones into expensive cross-node exchanges. Its planner can assign short sequences to larger groups when the smallest feasible groups would otherwise become stragglers.

- [WLB-LLM: Workload-Balanced 4D Parallelism for Large Language Model Training](../sources/2026-12/study-ca8b0e0a9797706009bb4822.md) · OSDI 2025
- [FlexSP: Accelerating Large Language Model Training via Flexible Sequence Parallelism](../sources/2026-12/study-2521f79be801690a7de70e7b.md) · ASPLOS 2025

### Tracing and absorbing pipeline delays

A late rank can report a normal collective duration because its peers were already waiting. Holmes uses labeled job logs to trace that rank’s preceding dependencies. Concurrent delays can obscure the cause. For hangs without completion times, Mycroft compares chunk preparation, submission and acknowledgments to distinguish GPU delays from network stalls. For recurring pipeline link delays, PipeMorph delegates transfers to CPUs and schedules extra forward passes within activation memory limits. On four H800s training GPT-2 7B with 30 ms of injected delay between stages two and three, iterations took 703 ms with ZeroBubble, 579 ms with PipeMorph-CPU and 398 ms with full PipeMorph. Rescheduling occurs between iterations, so sudden spikes can exhaust the available slack.

- [Holmes: Localizing Irregularities in LLM Training with Mega-scale GPU Clusters](../sources/2026-12/study-52731fd39d11ec78acad4298.md) · NSDI 2025
- [Mycroft: Tracing Dependencies in Collective Communication Towards Reliable LLM Training](../sources/2026-12/study-65724b9d556790078c58b6fa.md) · SOSP 2025
- [Attack of the Bubbles: Straggler-Resilient Pipeline Parallelism for Large Model Training](../sources/2026-12/study-1adb34900416748ede14ac80.md) · NSDI 2026

### Synchronization across distant clusters

Choose DreamDDP when sites can complete scheduled transfers before the next local step. It spreads averaging across iterations, covers every layer each period and waits for each layer’s backward pass before overwriting its weights. Earlier writes could corrupt gradients. On four nodes with 32 A6000s and 20 GB/s Ethernet emulating geographic links, DreamDDP trained a 175M-parameter Llama-2 with Adam on WikiText-2 to an unspecified training loss target in 105.07 seconds versus 127.10 for fully synchronized local Adam. These timings do not establish time to a common validation target. When clusters progress at different rates, Di-PS allows a short grace period, filters contributors consistently across layers and weights accepted updates by token count. Track rejected work because slow clusters can repeatedly fail the update filter even as aggregate throughput rises.

- [DreamDDP: Accelerating Low-Bandwidth Geo-Distributed LLM Training with Layer-wise Partial Synchronization](../sources/2026-12/study-2b570bd3d1dbf42d854f1955.md) · MLSys 2026
- [Di-PS: System-Algorithm Co-Design for Asynchronous and Heterogeneous Cross-cluster LLM Training at Scale](../sources/2026-12/study-3ae3f003136675ae2cb8def1.md) · NSDI 2026

### Scheduling spare capacity and resizing

Estimate how long spare capacity will remain available before resizing. For predictable pipeline gaps, PipeFill schedules pieces of independent jobs within measured time and memory budgets. Filling more of each gap can slow the primary job. FlexTrain borrows GPUs when expected throughput gains justify restart costs. Changing pipeline depth alone preserves computation order. Changing data parallelism too removes that guarantee. ByteCheckpoint can redistribute buffered tokens during resizing to preserve unconsumed samples. On HDFS, resharding tGPT 70B model and optimizer state from 2,400 to 4,800 H800s took ByteCheckpoint 62.10 seconds versus 126.30 with Megatron Distributed Checkpoint. Including CPU state raised ByteCheckpoint’s time to 401.21 seconds. The baseline lacked equivalent dataloader support.

- [PipeFill: Using GPUs During Bubbles in Pipeline-parallel LLM Training](../sources/2026-12/study-3cb4f8cacaea68a63bed4f93.md) · MLSys 2025
- [FlexTrain: Scalable Hybrid-Parallel Training with Elastic Resource Utilization and Consistent Accuracy](../sources/2026-12/study-4411e21313fa8a958f4acdd6.md) · MLSys 2026
- [ByteCheckpoint: A Unified Checkpointing System for Large Foundation Model Development](../sources/2026-12/study-060d3c2d8ad4a62fae9dfa96.md) · NSDI 2025

### Reconstructing optimizer state after failure

Choose PCcheck when full snapshots can overlap training. It publishes durable snapshots atomically and prevents late writers from replacing newer state. When synchronized gradients are already compressed, LowDiff can log them and replay Adam from a full checkpoint. Verify any batching that adds gradients together because preservation of both Adam moments remains unproven. For large expert models, MoEvement staggers full operator snapshots. Replay uses lower-precision weights for forward passes and input gradients until each operator’s master weights and optimizer state become available. It then resumes that operator’s updates in order. In 12-hour DeepSeek-MoE runs on 96 Azure A100s with controlled failures averaging ten minutes apart, useful training occupied 95.1% of wall time with MoEvement versus 72.8% with Gemini. Similar validation losses leave bitwise recovery unverified.

- [PCcheck: Persistent Concurrent Checkpointing for ML](../sources/2026-12/study-726c4d8be66ef88ea01b305e.md) · ASPLOS 2025
- [LowDiff: Efficient Frequent Checkpointing via Low-Cost Differential for High-Performance Distributed Training Systems](../sources/2026-12/study-c9d36909cbd71aab93c981c5.md) · SC 2025
- [Sparse Checkpointing for Fast and Reliable MoE Training](../sources/2026-12/study-64ffedc31f498f019d63877c.md) · NSDI 2026

### Localizing silent numerical errors

Use AEGIS for continuous matrix product checks. It computes checksums before BF16 rounding and confirms suspicious discrepancies by replaying selected tensor slices. One production fault occurred outside its instrumented Transformer backbone. To isolate suspect hardware after an anomaly, SDCHunter replays identical inputs on two replicas and uses a third to resolve disagreements. Identical corruption or a transient fault that fails to recur can defeat this check. For suspected software races, OpGuard fixes inputs, random draws, kernel choices and reduction order while leaving scheduling free to vary. It localized all 20 production failures to the faulty kernel or its first consumer. An adapted TTrace flagged 11. Row swaps can preserve OpGuard’s XOR fingerprints and delay localization until a downstream operation.

- [Safeguarding LLM Training at Scale: Online SDC Detection and Insights from 35 Million GPU Hours](../sources/2026-12/study-ad06c40ed96b589fafc044fe.md) · OSDI 2026
- [SDCs in the Wild: Characterizing and Diagnosing SDC-Defective GPUs in Production LLM Training (Operational Systems)](../sources/2026-12/study-d1f2dc1724cd5fba64613c42.md) · OSDI 2026
- [OpGuard: Bitwise Alignment for Precise and General Debugging of Production LLM Training](../sources/2026-12/study-b8533675e0551f20c7d27a71.md) · OSDI 2026

### What to measure

Run paired trials on the same cluster from identical weights, Adam state, seeds and document order. Fix precision and global tokens per update for layout and scheduling comparisons. Introduce length skew, link delays and preemption during checkpoint writes separately. Record useful tokens per step, per-rank waits, peak memory, median and 99th percentile step times, rejected updates and replayed work. Check diagnostic accuracy against the injected delays. Measure tokens consumed and elapsed time to a preset validation loss, including planning and restart. Compare restored weights, both Adam moments and next sample identifiers against an uninterrupted control at the same update, checking bitwise equality where promised.

[Read all Distributed Training notes](https://lauthu.github.io/ai_infra_news/study/distributed-training/)

## Other Systems

**How can you tell whether to change I/O granularity, pace network transfers or move work across nodes when a distributed workload stalls despite spare capacity?**

Start with a late request or stalled training step and trace the wait back to the operation that releases it. Count storage commands alongside bytes, check adapter queues before changing network routes, and determine whether idle GPUs can satisfy placement requirements together. Change one policy at the point of contention. Evaluate the result using requests completed on time or training progress that survives recovery, accounting for every host involved.

### Storage commands and read granularity

When small reads exhaust the flash command queue while bandwidth remains available, consider fetching additional bytes to combine requests. Neuralink places frequently coactivated neurons together, reads across short gaps and stops merging when bandwidth saturates. It favors caching isolated neurons because removing part of a contiguous run can fragment subsequent reads. The layout depends on representative profiling. On a OnePlus 12 running 16-bit OPT-6.7B on OpenWebText, latency rose from 802.01 ms per token with OpenWebText profiling to 1,031.41 ms with WikiText profiling. When random sampling wastes most rows in each decompressed page, Youmu changes the sampling order. Workers fetch disjoint sets of shuffled Parquet pages and reshuffle buffered rows. Check validation perplexity before adopting that tradeoff.

- [Neuralink: Fast on-Device LLM Inference with Neuron Co-Activation Linking](../sources/2026-12/study-4ccdd880dae61a01636e269e.md) · ASPLOS 2025
- [Youmu: Efficient Columnar Data Pipeline for LLM Training](../sources/2026-12/study-6b36f904d4b23d15c79f23e4.md) · MLSys 2025

### Checkpoint persistence and restart

Measure the training pause, persistence time and restart time separately. When snapshots arrive before previous writes finish, PCcheck overlaps transfers and persistence across snapshots. It protects the latest valid checkpoint and publishes a newer one atomically only after its data and metadata are durable. A late writer cannot move recovery backward. When worker counts change at restart, ByteCheckpoint maps global tensor regions to stored byte ranges so workers can retrieve the intersections they need. Resharding tGPT 70B model and optimizer state from 2,400 to 4,800 H800 GPUs on HDFS took 62.10 seconds versus 126.30 with Megatron Distributed Checkpoint. Including CPU state raised ByteCheckpoint’s time to 401.21 seconds. The baseline lacked equivalent dataloader support.

- [PCcheck: Persistent Concurrent Checkpointing for ML](../sources/2026-12/study-726c4d8be66ef88ea01b305e.md) · ASPLOS 2025
- [ByteCheckpoint: A Unified Checkpointing System for Large Foundation Model Development](../sources/2026-12/study-060d3c2d8ad4a62fae9dfa96.md) · NSDI 2025

### Lock traffic and admission order

Count remote reads per lock cycle and separate waiting times by requester type. If retries consume the lock server’s inbound capacity, ShiftLock queues writers and transfers ownership directly between them. After 16 consecutive writers it admits waiting readers to prevent starvation. With 240 clients across five hosts and one lock server using 100 Gbps ConnectX-5 adapters, ShiftLock averaged 0.36 remote reads per acquisition and release versus 7.92 for DSLR at 50% reads and 0.99 Zipfian skew. Longer recovery waits contributed to lower goodput than DSLR under simulated client failures. When local and remote requests overtake one another, FARLock coordinates separate queues through global tickets because CPU and RDMA atomics lack a shared atomicity guarantee.

- [ShiftLock: Mitigate One-sided RDMA Lock Contention via Handover](../sources/2026-12/study-95f12f027f34177cd3fe643b.md) · FAST 2025
- [FARLock: Asymmetric RDMA Locking Made Fair](../sources/2026-12/study-09e791c5e13298b90fd358c3.md) · OSDI 2026

### Forwarding delays and bandwidth contention

On an uncongested network, check how many forwarding masks packets traverse and whether large transfers delay small ones. ScalaCN estimates mask lookups at both endpoints and promotes active flows to exact matches under the first mask while preserving forwarding behavior. On 50 hosts with 15,000 offloaded flows per adapter, it reduced average forwarding latency by 30.5% against default Open vSwitch offloading. The production average was 15%. Frequent insertions can hurt workloads with little communication. When competing transfers cause the delay, Software-Controlled RDMA regulates data fetches per queue pair and redistributes unused bandwidth. On BlueField-3 over 100 Gb/s Ethernet, limits below 1 Gb/s reduced utilization, while a 1 Gb/s minimum weakened fairness beyond 100 competing flows.

- [Mitigating Scalability Walls of RDMA-based Container Networks](../sources/2026-12/study-7664781f88a2c901600c7755.md) · NSDI 2025
- [White-Boxing RDMA with Packet-Granular Software Control](../sources/2026-12/study-e2a68c34fe4072b715c12e33.md) · NSDI 2025

### Receiver completion and data visibility

Choose a completion signal that accounts for the last operation required before the receiver can use the payload. BURST supports ordinary Ethernet adapters communicating with hardware RDMA peers. Its GPU send path reads payloads directly from GPU memory, but its software receive path still copies data into application buffers. When using Intel’s copy accelerator, BURST reports completion only after the asynchronous copy finishes. For out-of-order transfers, fabric-lib counts tagged writes after their payloads arrive. Once the expected count is reached, the host signals the GPU. PCIe ordering ensures that preceding payload writes are visible before that signal. Check that peers have equal adapter counts per GPU and measure submission costs as peer counts grow. On H100 GPUs with ConnectX-7, DeepSeek-V3 decoding reached 67.666 tokens/s with fabric-lib versus 65.785 with DeepEP at batch size eight. At batch size 32, DeepEP narrowly led.

- [BURST: Seeking High-performance, Interoperability and Scalability in Soft-RDMA](../sources/2026-12/study-182346681f932c8cc93e25cd.md) · NSDI 2026
- [fabric-lib: RDMA Point-to-Point Communication for LLM Systems](../sources/2026-12/study-d39bb0f21231feba6b45cc42.md) · MLSys 2026

### Partitioning under tight deadlines

Identify which resource prevents another request from running before splitting a service. When embedding lookups exhaust host resources, Prism moves CPU-intensive work to separate nodes, bundles tensors and limits simultaneous transfers into each GPU node. For Model-XS, an eight-A100 server supported up to 24 GPU-side instances versus two monolithic instances, yielding nine times the goodput under a 25 ms limit. That comparison requires additional CPU nodes. With requests executed sequentially, disaggregation increased average latency by 10–38% relative to monolithic serving. For heterogeneous GPUs, PPipe sizes pools according to each stage’s aggregate throughput and reserves bandwidth at both endpoints. Check whether the deadline leaves room for intermediate transfers. On HC1-S, PPipe gained nothing over No-Partitioning when the deadline was twice the latency of a single request on an L4. Both configurations used PPipe’s scheduler.

- [GPU-Disaggregated Serving for Deep Learning Recommendation Models at Scale](../sources/2026-12/study-53e0f5649d1f4f1af4e2fe69.md) · NSDI 2025
- [PPipe: Efficient Video Analytics Serving on Heterogeneous GPU Clusters via Pool-Based Pipeline Parallelism](../sources/2026-12/study-72bdc5b9fe174ae9f247c73a.md) · USENIX ATC 2025

### Duration of spare GPU capacity

Match scheduling decisions to how long capacity can remain available. PipeFill fits operations into profiled pipeline gaps while respecting dependencies and memory limits. On 16 V100 GPUs training a 5B-parameter model with one pipeline replica, targeting 68% of each gap added approximately 7.39 TFLOPS per GPU over GPipe alone with under 2% training slowdown. Filling more of each gap substantially increased overhead. For longer openings, FlexTrain estimates whether increased throughput can repay resizing costs. It changes pipeline depth while holding data parallelism fixed to preserve computation order. For independent jobs that may face eviction, Alibaba’s SpotGPU estimates lost work from GPU count and elapsed time since the last checkpoint, then selects the node with the lowest combined eviction cost.

- [PipeFill: Using GPUs During Bubbles in Pipeline-parallel LLM Training](../sources/2026-12/study-3cb4f8cacaea68a63bed4f93.md) · MLSys 2025
- [FlexTrain: Scalable Hybrid-Parallel Training with Elastic Resource Utilization and Consistent Accuracy](../sources/2026-12/study-4411e21313fa8a958f4acdd6.md) · MLSys 2026
- [Heterogeneity at Hyperscale: Characterization and Scheduling of Large Production AI Clusters at Alibaba (Operational Systems)](../sources/2026-12/study-cd2deb6daee5cec2f5301eef.md) · OSDI 2026

### What to measure

Replay the same training trace on a fixed GPU cluster and storage network. Compare one outstanding checkpoint with two, holding the model, global batch, input order, save interval, memory budget and storage capacity fixed. Repeat each pair with identical interruptions, once restoring the original worker count and once halving it. Include optimizer state and buffered samples throughout. In a separate concurrency trial, force different snapshot completion orders across workers and interrupt publication. Verify that every worker restores the same committed step and resumes with the expected samples. Report training stalls, network bytes, restart time and unrepeated training steps per second including recovery time.

[Read all Other Systems notes](https://lauthu.github.io/ai_infra_news/study/other-systems/)

## Adjacent Research

**Under a fixed accelerator budget, when should a serving team improve the first response, generate alternatives or spend more time checking which answer to return?**

Start by tracing failed requests through retrieval, generation and selection. Test retrieval first if supplying verified evidence repairs the answer. Improve selection if a correct candidate was already available. Explore additional strategies when candidates repeat the same mistake despite adequate evidence. Training speed, batched network calls and accuracy across multiple attempts provide indirect evidence for these decisions. A serving experiment must establish how often the user receives a correct answer before the deadline.

### Retrieval coverage and evidence conflicts

Try NV-Embed-v2 when relevant passages frequently fall outside the retrieved set. Its staged training uses in-batch negatives for retrieval and disables them when mixing tasks to avoid penalizing valid matches. Across 15 retrieval tasks with a 512-token limit, it achieved 62.65 nDCG@10 points versus 61.37 for single-stage training without in-batch negatives. Reranking and semantic similarity scores slipped. When correct evidence already appears alongside convincing distractors, test Backtracking Correction. It teaches the reader to revise erroneous document assessments following a correct prefix. One documented failure confused people sharing a name. Hold document lists fixed when evaluating the reader, verify entity identity independently and measure retrieval and reading latency separately.

- [NV-Embed: Improved Techniques for Training LLMs as Generalist Embedding Models](../sources/2026-12/study-f345b8724e6355929a20adbf.md) · ICLR 2025
- [Training Large Language Models for Retrieval-Augmented Question Answering through Backtracking Correction](../sources/2026-12/study-fa85455660008dec1b58bef2.md) · ICLR 2025

### Training example selection

Consider SPICE when the fine-tuning budget limits how many examples can be processed. It caches gradients from a proxy checkpoint and penalizes conflicting directions while allowing sufficiently informative examples to survive. On eight H20 GPUs, Qwen2-7B tuned with SPICE satisfied every instruction on 38.6% of IFEval prompts versus 30.6% with Fisher selection at the same 10% data budget. End-to-end times were unavailable. Consider ADAPT when examples recur as the model changes. It retains examples and refreshes validation embeddings to adjust their loss weights. Its pretraining experiment reused nine billion unique tokens for approximately 5.6 epochs, leaving single-pass benefits uncertain. Compare checkpoints at equal training cost, including selection and embedding refreshes, then measure first-response accuracy on unfamiliar traffic.

- [SPICE: Submodular Penalized Information-Conflict Selection for Efficient Large Language Model Training](../sources/2026-12/study-906dff8035985b0bbe378509.md) · ICLR 2026
- [Rethinking Data Curation in LLM Training: Online Reweighting Offers Better Generalization than Offline Methods](../sources/2026-12/study-4ac236358a3d5f101d993faf.md) · ICLR 2026

### Diversity across parallel generations

Choose Set Supervised Fine-Tuning (SSFT) when training questions have multiple solution traces and six parallel generations fit the serving budget. SSFT assigns different starting tags to traces using their first 1,000 tokens. Strategies that diverge later can escape detection. Diversity Quality Optimization (DQO) offers another option when sampled responses can be scored during training. It rewards each response for adding independent directions to the group's semantic embeddings. On GSM8K with Qwen2.5-Math-1.5B at temperature 1.0, DQO raised best-of-ten reward from GRPO's 87.9 to 91.2 points while single-response reward slipped from 76.8 to 76.3. Some solutions acquired irrelevant material. Measure returned-answer accuracy and generated tokens across branch counts using the intended production selector.

- [Training Large Language Models To Reason In Parallel With Global Forking Tokens](../sources/2026-12/study-2b66a47145958c63e3bf751f.md) · ICLR 2026
- [Post-training Large Language Models for Diverse High-Quality Responses](../sources/2026-12/study-26e336b9be8ec258a4e93e8f.md) · ICLR 2026

### Feedback during candidate search

Use Scattered Forest Search (SFS) when execution can supply discriminating feedback between edits. SFS explores different initial programs and repair directions while retaining promising estimates after unsuccessful edits. Across 200 APPS problems and ten iterations with GPT-3.5-turbo-0613, SFS found a correct program on 32.5% of problems versus 23.0% for Best of N. Selected submissions achieved pass@1 of 20.5% versus 19.5%. Six generated validation tests could misrank candidates. When intermediate feedback is scarce but training outcomes are available, consider RLAD's learned strategy suggestions. Its proposer receives little guidance when every suggestion produces the same outcome. Test generation with and without suggestions, charge all proposal and reflection calls, and distinguish candidate coverage from submission accuracy.

- [SFS: Smarter Code Space Search improves LLM Inference Scaling](../sources/2026-12/study-d19f22f31db004aa57ae2670.md) · ICLR 2025
- [RLAD: Training LLMs to Discover Abstractions for Solving Reasoning Problems](../sources/2026-12/study-99819d2e250d44db931e7de1.md) · ICLR 2026

### Confidence and escalation

Consider ConfTuner when graded answers are available for fine-tuning and the router needs confidence from a single response. It trains discrete confidence tokens using a Brier loss. On HotpotQA, ten-bin expected calibration error for Llama-3.1-8B-Instruct fell from 0.4803 to 0.0405 with greedy decoding, while answer accuracy fell from 36.2% to 33.2%. If the decoder already produces multiple beams, evaluate beam-weighted Dissimilarity. It keeps the greedy answer fixed and weights entailment disagreement by probability within the beam. Width one leaves almost no disagreement signal. Its advantage over multinomial sampling on TriviaQA reversed on HotpotQA. Compare residual errors at equal escalation rates and include entailment scoring and downstream correction in latency measurements.

- [ConfTuner: Training Large Language Models to Express Their Confidence Verbally](../sources/2026-12/study-b325ce2ab36cb1fb7c2eb0f3.md) · NeurIPS 2025
- [Don't Throw Away Your Beams: Improving Consistency-based Uncertainties in LLMs via Beam Search](../sources/2026-12/study-0d9182fa869ff030da792920.md) · ICLR 2026

### Item identity and purchase history

Choose MQL4GRec when distinct products must remain individually addressable after quantizing text and images. It resolves identifier collisions by reassigning final tokens and revisiting earlier levels when necessary. Its reranker rewards items appearing in both modality beams. On Amazon Video Games, multimodal pretraining reduced text-based NDCG@10 from 0.0531 to 0.0521 before reranking. Test each modality separately and include products with missing content. Choose ActionPiece when relationships across successive actions matter and features within each action are unordered. Its merge weights account for feature permutations while preserving chronology. Inference averages scores across five segmentations. Compare one and five segmentations on identical histories with a fixed device count to establish whether ranking gains justify additional serving work.

- [Multimodal Quantitative Language for Generative Recommendation](../sources/2026-12/study-28a82587bd16c6b909bc436b.md) · ICLR 2025
- [ActionPiece: Contextually Tokenizing Action Sequences for Generative Recommendation](../sources/2026-12/study-25efed549cccc2f6a745a7d2.md) · ICML 2025

### Parallel execution and memory limits

Consider speculative diffusion sampling when several proposed states can share a verification batch. At temperature one, its Gaussian correction preserves the discretized target distribution, but the first rejection discards subsequent proposals. On CIFAR-10 at stochasticity 0.25, it required 39.31 target calls versus 100 for conventional U-Net sampling. Each batch counted once regardless of size, and elapsed time was unreported. Fixed-point parallel training for spiking networks illustrates the memory constraint. For 512-step MNIST batches of 256 on one A100, it took 0.0803 seconds per batch versus 1.701 for backpropagation through time, using 4,264 versus 3,238 MB. Neither experiment establishes language model serving latency. Sweep parallel width under concurrent load and record discarded work, peak memory and throughput.

- [Accelerated Diffusion Models via Speculative Sampling](../sources/2026-12/study-a0966e6f525e003fa113be1f.md) · ICML 2025
- [Efficient Parallel Training Methods for Spiking Neural Networks with Constant Time Complexity](../sources/2026-12/study-339887c385ba2f34a389e747.md) · ICML 2025

### What to measure

Replay identical held-out requests at their original arrival intervals on matched accelerators, alternating the production baseline with one change per run. Fix the corpus snapshot, batching policy, output limits and accelerator allocation. Repeat across seeds at typical and peak load. Count a request as successful only when an independent grader accepts the returned answer before its deadline. Include queueing, retrieval, verification, escalation and retries in elapsed time. Report paired confidence intervals for success-rate changes alongside p99 latency, peak memory and accelerator-seconds per success. Define failure groups from baseline traces so each comparison covers the same requests.

[Read all Adjacent Research notes](https://lauthu.github.io/ai_infra_news/study/adjacent-research/)
