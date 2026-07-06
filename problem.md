# Research Task: Coloring Reconfiguration

## Problem Description

Let $C = \{0, 1,\dots, k-1\}$ be the color set for **$k$-Recoloring**. We define a recolorability digraph on $C$ as a digraph $\overrightarrow{R} = (V(\overrightarrow{R}),A(\overrightarrow{R}))$ with $V(\overrightarrow{R})=C$; the idea is that each arc in $A(\overrightarrow{R})$ represents a pair of colors allowed to be recolored directly.

Then **$k$-Recoloring** under the recolorability constraint $\overrightarrow{R}$ is formulated as follows:

* **Given:** A graph $G$ and $k$-colorings $\alpha$ and $\beta$ of $G$.
* **Problem:** Determine if there exists a sequence $\mathcal{W}=(\alpha = \gamma_0, \gamma_1, \dots, \gamma_\ell = \beta)$ of $k$-colorings of $G$ such that for each $i\in\{1, 2, \dots, \ell\}$, there exists $v\in V(G)$ with $(\gamma_{i-1}(v), \gamma_{i}(v)) \in A(\overrightarrow{R})$ and for all $w\in V(G)\setminus \{v\}$, $\gamma_{i-1}(w)=\gamma_i(w)$ (such a sequence $\mathcal{W}$ is called an **$(\alpha,\beta)$-reconfiguration sequence**).

Osawa showed that **$k$-Recoloring Under $\overrightarrow{R}$-Recolorability** can be NP-hard even when $\overrightarrow{R}$ is a polytree (i.e., a directed graph whose underlying undirected graph is a tree), and solvable in polynomial time when $\overrightarrow{R}$ is an arborescence (i.e., a directed rooted tree) *(Coloring Reconfiguration Problems and Their Generalizations. 2020)*.

Fuji et al. showed that the problem is solvable in linear time when $\overrightarrow{R}$ is a multitree (i.e., a directed acyclic graph (DAG) in which there exists at most one directed path between any two vertices) satisfying the condition (S):

* **(S)** Let $(c_0,c_1,\dots,c_\ell)$ be any directed path in $\overrightarrow{R}$ and $i,j\in\{0,1,\dots, \ell\}$. If $c_i$ has indegree $>1$ and $c_j$ has outdegree $>1$, then either $i\leq j$, $i=\ell$, or $j=0$.
*(Algorithms for coloring reconfiguration under recolorability digraphs, 2022)*

We focus on the problem under multitree recolorabilities. **Your main task is to find a graph class of recolorability digraphs such that the problem is solvable in polynomial time under that constraint.** A broader subclass of multitrees is preferable. Structural conditions are preferable; however, any other condition that can be determined in polynomial time is acceptable.

---

## Current Research Knowledge

This section describes the progress of ongoing research (unpublished). Use this appropriately for your reasoning. For complete proofs, refer to `docs/research_note.tex`.

This section introduces a greedy algorithm for the coloring reconfiguration problem under the $\overrightarrow{R}$ recolorability constraint. It also introduces conditions on the recolorability constraints under which the problem can be decided by the greedy algorithm.

Given an undirected graph $G$ and $k$-colorings $\alpha, \beta$, if a transition from $\alpha$ to $\beta$ is possible, it is easy to observe that there must be a path from $\alpha(v)$ to $\beta(v)$ on $\overrightarrow{R}$ for any vertex $v \in V(G)$. This yields the following trivial necessary condition (PR) for transition:

* **(PR)** For any vertex $v \in V(G)$, $\alpha(v) \leq \beta(v)$ holds.

*"PR" stands for "Pointwise Reachability".*

For an instance $(G, \alpha, \beta)$ of the coloring reconfiguration problem under the $\overrightarrow{R}$ recolorability constraint, we define a directed graph $\overrightarrow{G}_{\alpha,\beta}$ as follows:

**Definition 1:**
Let $G$ be an undirected graph, and $\alpha, \beta$ be $k$-colorings of $G$ satisfying the (PR) condition. First, we define a directed graph $\overrightarrow{G}^1_{\alpha,\beta}$ as:


$$V(\overrightarrow{G}^1_{\alpha,\beta}) \coloneqq V(G)$$

$$A(\overrightarrow{G}^1_{\alpha,\beta}) \coloneqq \{(v,w) \mid \{v,w\} \in E(G) \text{ and } \alpha(w) \in [\alpha(v),\beta(v)]\}$$

Next, we define a directed graph $\overrightarrow{G}^2_{\alpha,\beta}$ as:


$$V(\overrightarrow{G}^2_{\alpha,\beta}) \coloneqq V(G)$$

$$A(\overrightarrow{G}^2_{\alpha,\beta}) \coloneqq \{(v,w) \mid \{v,w\} \in E(G) \text{ and } \beta(v) \in [\alpha(w),\beta(w)]\}$$

Finally, the directed graph $\overrightarrow{G}_{\alpha,\beta}$ is defined as the union of $\overrightarrow{G}^1_{\alpha,\beta}$ and $\overrightarrow{G}^2_{\alpha,\beta}$. That is:


$$V(\overrightarrow{G}_{\alpha,\beta}) \coloneqq V(G)$$

$$A(\overrightarrow{G}_{\alpha,\beta}) \coloneqq A(\overrightarrow{G}^1_{\alpha,\beta}) \cup A(\overrightarrow{G}^2_{\alpha,\beta})$$

The following (NTC) condition is a necessary condition for a transition from $\alpha$ to $\beta$:

* **(NTC)** $\overrightarrow{G}_{\alpha,\beta}$ does not contain any cycle of length 2.

*"NTC" stands for "No Length-two Cycle".*

**Lemma 1:** Let $(G, \alpha, \beta)$ be an instance under the $\overrightarrow{R}$ constraint. If an $(\alpha,\beta)$-reconfiguration sequence exists, the (NTC) condition holds.

* **(DAG)** $\overrightarrow{G}_{\alpha,\beta}$ does not contain any directed cycle.

**Lemma 2:** Let $(G, \alpha, \beta)$ be an instance under the $\overrightarrow{R}$ constraint. If the (DAG) condition is satisfied, an $(\alpha,\beta)$-reconfiguration sequence exists.

Since the structure of $\overrightarrow{G}_{\alpha,\beta}$ depends on the input graph $G$, it is difficult to analyze it uniformly for arbitrary instances. Therefore, we introduce the **Path Relation Graph**, which is crucial for analyzing $\overrightarrow{G}_{\alpha,\beta}$ uniformly.

**Definition 2:**
The path relation graph $\mathscr{P}_{\overrightarrow{R}}$ for $\overrightarrow{R}$ is defined as follows:


$$V(\mathscr{P}_{\overrightarrow{R}}) := \{[c, d] \mid c, d \in V(\overrightarrow{R}), c \leq d\}$$

$$A(\mathscr{P}_{\overrightarrow{R}}) := \{([a, b],[c, d]) \mid  c \in[a, b]\} \cup \{([a, b],[c, d]) \mid  b \in[c, d]\}$$

### Algorithm 1: Greedy Algorithm under Multitree Constraints

**Given:** An instance $(G, \alpha, \beta)$ under the $\overrightarrow{R}$ constraint.

1. **Step 1:** Check if the (PR) condition is satisfied. If not, output "No" and terminate.
2. **Step 2:** Construct $\overrightarrow{G}_{\alpha,\beta}$.
3. **Step 3:** Check the (NTC) and (DAG) conditions. If it violates (NTC), output "No". If it satisfies (DAG), output "Yes" and terminate.
4. **Step 4:** Decompose $\overrightarrow{G}_{\alpha,\beta}$ into Strongly Connected Components (SCC).
5. **Step 5:** Let $S$ be a sink SCC (most downstream) of $\overrightarrow{G}_{\alpha,\beta}$. Let $\alpha_v$ be the coloring obtained by changing the color of vertex $v$ from $\alpha$ by one step. Arbitrarily choose a vertex $v \in S$ such that the (NTC) condition holds for $(G,\alpha_v,\beta)$ (i.e., no length-2 cycle is created in $\overrightarrow{G}_{\alpha_v,\beta}$). If no such vertex $v$ exists, output "No" and terminate.
6. **Step 6:** Set $\alpha \gets \alpha_v$ and repeat from Step 2.

The greedy algorithm does not always work correctly for arbitrary $\overrightarrow{R}$. For general constraints, if an instance is a "No" instance (no valid sequence exists), the algorithm always outputs "No". However, if an instance is a "Yes" instance, the algorithm might still output "No".

If, for a fixed $\overrightarrow{R}$, the greedy algorithm always outputs "Yes" for any "Yes" instance, the problem under this $\overrightarrow{R}$ can be decided in polynomial time by the greedy algorithm. We call such a constraint a **greedy-decidable recolorability constraint**.

**Theorem 1:** If the recolorability constraint $\overrightarrow{R}$ is greedy-decidable, the coloring reconfiguration problem under $\overrightarrow{R}$ can be solved in polynomial time.

We introduce sufficient conditions (CP), (CV), and (NCE) for $\overrightarrow{R}$ to be greedy-decidable. Whether $\overrightarrow{R}$ satisfies these conditions can be determined in finite time.

* **(CP)** Let $p_0, p_1, p_2 \in V(\mathscr{P}_{\overrightarrow{R}})$, and suppose there exists a directed walk $(p_0, p_1, p_2 , \dots, p_k = p_0)$ in $\mathscr{P}_{\overrightarrow{R}}$ satisfying $(p_{i+1}, p_i) \notin A(\mathscr{P}_{\overrightarrow{R}})$ for $i = 0, 1, \dots, k-1$. Then, one of the following holds:
* $(p_2, p_1^+) \in A(\mathscr{P}_{\overrightarrow{R}})$.
* $s(p_1^+) \leq t(p_0)$.



**Theorem 2:** If $\overrightarrow{R}$ satisfies (CP), then $\overrightarrow{R}$ is a greedy-decidable recolorability constraint.

The (CP) condition ensures that when a vertex $v$'s color is changed in Step 5, any directed cycle in $\overrightarrow{G}_{\alpha,\beta}$ containing $v$ is maintained in $\overrightarrow{G}_{\alpha_v,\beta}$. The (CP) condition characterizes $\overrightarrow{R}$ satisfying the following (DAG-check) property:

* **(DAG-check)** For any instance $(G, \alpha, \beta)$ under $\overrightarrow{R}$, if an $(\alpha,\beta)$-reconfiguration sequence exists, the instance satisfies the (DAG) condition.

**Theorem 3:** $\overrightarrow{R}$ satisfies (DAG-check) if and only if it satisfies (CP).

The (CV) condition describes a property where, as long as $\overrightarrow{G}_{\alpha,\beta}$ has no length-2 cycles, it is always possible to transition without creating new length-2 cycles.

* **(CV)** Let $\mathscr{C} = (p_0, p_1, \dots, p_{l-1}, p_k=p_0)$ be a directed cycle in $\mathscr{P}_{\overrightarrow{R}}$ satisfying $(p_{i+1}, p_i) \notin A(\mathscr{P}_{\overrightarrow{R}})$ for $i = 0, 1, \dots, k-1$. Then, there exists $j \in \{0, 1, \dots, k-1\}$ such that $(p_{j+1}, p_j^+) \notin A(\mathscr{P}_{\overrightarrow{R}})$.

**Theorem 4:** If $\overrightarrow{R}$ satisfies (CV), then $\overrightarrow{R}$ is a greedy-decidable recolorability constraint.

The (CV) condition characterizes $\overrightarrow{R}$ satisfying the following (NTC-check) property:

* **(NTC-check)** For any instance $(G, \alpha, \beta)$ under $\overrightarrow{R}$, if it satisfies (NTC), an $(\alpha,\beta)$-reconfiguration sequence exists.

**Theorem 5:** $\overrightarrow{R}$ satisfies (NTC-check) if and only if it satisfies (CV).

**Lemma 3:** Let $(G, \alpha, \beta)$ be an instance under $\overrightarrow{R}$ where $G$ is a cycle graph. If an $(\alpha,\beta)$-reconfiguration sequence exists, the greedy algorithm always outputs "Yes".

The (NCE) condition ensures that if no new cycles appear in the auxiliary graph during the greedy process, any cycle present in the final state $\overrightarrow{G}_{\gamma,\beta}$ was also present in the initial $\overrightarrow{G}_{\alpha,\beta}$.

* **(NCE)** Let $p_0, p_1 \in V(\mathscr{P}_{\overrightarrow{R}})$, and suppose there exists a directed walk $(p_0, p_1, \dots, p_k = p_0)$ in $\mathscr{P}_{\overrightarrow{R}}$ satisfying $(p_{i+1}, p_i) \notin A(\mathscr{P}_{\overrightarrow{R}})$ for $i = 0, 1, \dots, k-1$. Then, for any $p_0' \in V(\mathscr{P}_{\overrightarrow{R}})$ such that there exists a directed walk $(p_0', p_1' = p_1^+, \dots, p_\ell'=p_0)$ satisfying $(p_{i+1}', p_i') \notin A(\mathscr{P}_{\overrightarrow{R}})$ for $i = 0, 1, \dots, \ell-1$, it holds that $(p_0', p_1) \in A(\mathscr{P}_{\overrightarrow{R}})$.

**Theorem 6:** If $\overrightarrow{R}$ satisfies (NCE), then $\overrightarrow{R}$ is a greedy-decidable recolorability constraint.

### Experimental Data and Tooling

You can use the FTMR library to check if a multitree satisfies the (CP), (CV), and (NCE) conditions. For details, see `docs/CLAUDE_FTMR_INTERFACE.md`. Exploring multitrees that satisfy the (CP), (CV), and (NCE) conditions and defining a generalized solvable graph class based on them is a promising direction.

We conducted computational experiments to check whether all polytrees (a subclass of multitrees) with up to 12 vertices satisfy the introduced conditions.

**Table 1: Results of Computational Experiments**

| Number of Vertices $n$ (Count) | (CP) | (CV) | (NCE) | Satisfies None |
| --- | --- | --- | --- | --- |
| $n=1$ (1) | 1 | 1 | 1 | 0 |
| $n=2$ (2) | 2 | 2 | 2 | 0 |
| $n=3$ (4) | 4 | 4 | 4 | 0 |
| $n=4$ (16) | 16 | 16 | 16 | 0 |
| $n=5$ (48) | 48 | 48 | 48 | 0 |
| $n=6$ (192) | 192 | 192 | 192 | 0 |
| $n=7$ (704) | 704 | 704 | 704 | 0 |
| $n=8$ (2,944) | 2,944 | 2,942 | 2,944 | 0 |
| $n=9$ (12,032) | 12,030 | 11,996 | 12,032 | 0 |
| $n=10$ (54,272) | 54,242 | 53,814 | 54,270 | 0 |
| $n=11$ (240,640) | 240,220 | 236,632 | 240,577 | 9 |
| $n=12$ (1,128,448) | 1,124,400 | 1,096,138 | 1,127,264 | 238 |

From these experiments, we obtained the following theorem:
**Theorem 7:** For any polytree $\overrightarrow{R}$ with 10 or fewer vertices, the coloring reconfiguration problem under the $\overrightarrow{R}$ constraint can be solved in polynomial time by the greedy algorithm.