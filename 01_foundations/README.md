# Module 1: Introduction to Context Engineering

## Overview & Core Theory

Language models are inherently **stateless inference engines** [1]. They do not retain internal state or persistent memory between execution calls [1]. Every time an API call is made to an LLM, the model processes only the tokens supplied within that specific call's context window [2]. 

If an LLM remembers nothing between calls, multi-turn conversations and agentic workflows function because the relevant message history, system directives, tool outputs, and retrieved data are **re-supplied** on every turn [1, 2].

```
Call 1: [User Prompt 1]
Call 2: [User Prompt 1, Assistant Response 1, User Prompt 2]
Call 3: [User Prompt 1, Assistant Response 1, User Prompt 2, Assistant Response 2, User Prompt 3]
```

### Definition: Context Engineering vs. Prompt Engineering

* **Context Engineering**: The practice of deliberately designing, selecting, structuring, and optimizing the information provided to an LLM so it produces accurate, grounded, and reliable outputs [10, 18]. It focuses on *what information to supply and how to structure it* [12].
* **Prompt Engineering**: The practice of refining instructions, phrasing, formatting constraints, and few-shot examples [12]. It focuses on *how to instruct the model* [12].

---

## The 7 Components of Context

Context is often incorrectly simplified to just "message history" [4]. In production AI systems, context consists of up to seven distinct components [4]:

| # | Component | Description |
|---|---|---|
| 1 | **Message History** | Running record of prior prompts and assistant responses that enables reference resolution [4, 5]. |
| 2 | **Current User Prompt** | The immediate query or instruction to answer [4, 5]. |
| 3 | **System Instruction** | Foundational rules governing persona, behavior, constraints, output style, and safety boundaries [4, 5, 22]. |
| 4 | **Tool / Function Schemas** | JSON descriptions of available external tools, parameter schemas, and data types [4, 7]. |
| 5 | **Tool Calls & Outputs** | JSON requests emitted by the model and the corresponding data returned from execution [4, 15]. |
| 6 | **Injected Information (RAG)** | Retrieved document chunks inserted into context to ground responses in private data [4, 8]. |
| 7 | **Memory & Parameters** | Persisted user facts/preferences plus inference parameters (temperature, top-p, top-k) [4, 8]. |

### System Setup Variations

Different AI system architectures utilize different context subsets [9]:
* **Simple Chatbot**: Message history, Current user prompt, System instruction, Memory, and Parameters [9].
* **Agentic System**: Adds Tool schemas and Tool calls & outputs [9].
* **RAG System**: Adds Injected retrieved content, often omitting tool schemas [9].

---

## Conceptual Frameworks & Analogies

1. **The Ghajini Analogy**: LLMs lose their memory instantly after generating output [1]. Re-supplying context creates the illusion of persistent memory [1].
2. **Onboarding an Intern**: Prompt engineering is explaining standard procedures (how to test) [12]. Context engineering is handing over selective codebase files (what data to work with) [12].
3. **The World-Class Kitchen**: The LLM is a master chef [19]. The Context Engineer is the sous-chef who selects fresh ingredients from the pantry, discards clutter, and organizes the limited prep counter so the chef can excel [22].
4. **Powerful CPU, Bad RAM**: A high-tier LLM given cluttered, low-quality context underperforms a cheaper model with clean context [19].
5. **The Director and the Actor**: The system instruction acts as the director's script (constitution), guiding how an adaptable actor (the LLM) behaves for a specific application [23, 24].

---

## The Three Golden Rules of Context Engineering

1. **Curate, Don't Maximize**: Selecting high-signal context is superior to stuffing the context window [21, 22].
2. **Manage Regardless of Window Size**: Large context windows do not prevent attention dilution or lost-in-the-middle context rot [19, 28].
3. **Position Matters, Not Just Presence**: Placing static elements at the top and dynamic elements at the bottom optimizes KV cache reuse and model attention [32].
