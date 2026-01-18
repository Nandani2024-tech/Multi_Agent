🛠 Declarative Multi-Agent Orchestration Engine (YAML-Driven)
Overview

This project implements a declarative, YAML-based multi-agent orchestration engine that allows developers to define and execute complex agent collaboration workflows without writing orchestration code.

Instead of embedding control flow, agent wiring, and execution logic in imperative code, the entire collaboration model is expressed as configuration-as-code, inspired by infrastructure-as-code systems such as Terraform and Kubernetes.

Core Principle:

Configuration defines collaboration. Execution is automatic.

Motivation
Why Declarative Multi-Agent Orchestration?

Current multi-agent systems require developers to:

Manually manage agent lifecycles

Write custom pipelines for sequencing or parallelism

Explicitly pass context between agents

Hard-code delegation and tool logic

This approach is:

Code-heavy and repetitive

Hard to prototype and iterate

Difficult to audit or reason about

Inaccessible to non-experts

Key Question:

Why should orchestration logic live in code instead of configuration?

Key Idea:
Multi-agent systems should be defined the same way infrastructure is defined:

What agents exist

What their roles and goals are

How they collaborate

In what order or structure they execute

All of this is expressed declaratively in YAML.
The engine handles parsing, validation, execution, context passing, tool invocation, and output rendering.

System Capabilities
Must-Have Features (Implemented)

Declarative agent definitions

YAML parser with validation and typo correction

Sequential orchestration

Parallel orchestration with aggregation

Automatic context passing

Sub-agent delegation

Deterministic execution flow

Console-based execution and output

Tool usage via registry (MCP-ready)

Interoperability across LLM providers

Persistent memory and audit logging

Explicit Non-Goals (Out of Scope)

UI dashboards

Distributed execution

Advanced retries or scheduling

Arbitrary dependency graphs (DAGs)

High-Level Architecture
YAML Config
   │
   ▼
ConfigParser
   │
   ▼
OrchestrationConfig (Schema-Validated)
   │
   ▼
Orchestrator
   ├── Sequential Runner
   └── Parallel Runner
         │
         ▼
     AgentRunner
       ├── LLM Calls
       ├── Tool Execution
       ├── Delegation
       └── Memory / Logs


Each layer has a single responsibility, ensuring clarity and extensibility.

YAML Configuration Model
Agent Definition
agents:
  - id: researcher
    role: Research Assistant
    goal: Find insights about electric vehicles
    model: ollama/llama3.2
    tools:
      - python


Agent fields:

Field	Description
id	Unique identifier (required)
role	Human-readable role
goal	Objective or task
model	Provider/model string
tools	Allowed tools
sub_agents	Agents this agent can delegate to
Sequential Workflow
workflow:
  type: sequential
  steps:
    - agent: researcher
    - agent: writer


Execution semantics:

Agents run strictly in order

Output of agent N becomes context for agent N+1

Fully deterministic

Parallel Workflow with Aggregation
workflow:
  type: parallel
  branches:
    - backend
    - frontend
  then:
    agent: reviewer


Execution semantics:

Branch agents run concurrently

Outputs are collected and concatenated

Aggregator agent receives combined context

Execution Semantics & Determinism
Sequential Mode

Context flows linearly

No hidden state

Same input → same execution order

Parallel Mode

True concurrency via thread pool

Explicit aggregation step (then)

No race conditions in context handling

Tool Usage

Agents may call at most one tool per reasoning cycle

Tools are invoked via strict JSON contracts

Final synthesis step disables tools entirely

Agent Runtime Model

Each agent executes in two controlled phases:

Tool-Enabled Reasoning – Agent may request a tool using JSON only

Final Synthesis – Tool output is injected; tools are disabled; agent produces final response

Prevents:

Tool misuse loops

Hallucinated tool chaining

Unbounded execution

Sub-Agent Delegation

Delegation is implemented as a first-class tool:

{
  "tool": "delegate",
  "args": {
    "agent_id": "helper",
    "task": "Analyze this dataset"
  }
}


No special orchestration logic required

Recursive delegation supported

Fully declarative and auditable

Tool System (MCP-Ready)
Tool Registry

Centralized ToolRegistry

Decorator-based registration

Safe execution wrapper

Argument normalization for AI robustness

Built-In Tools

python – execute Python code

file_read – read local files safely

read_memory – retrieve stored knowledge

recall_everything – query long-term memory

Adding a new tool requires no engine changes.

Memory & Auditability
Persistent Memory

SQLite-backed key-value store

Long-term recall across runs

Audit Logs

Every tool use recorded

Agent actions timestamped

Enables debugging and inspection

Makes the system transparent and reviewable, not a black box.

Model Interoperability

Supports multiple providers via a unified interface:

OpenAI

Google Gemini

Groq

Ollama (local-first)

Model specification example:

model: ollama/llama3.2


Fallback handling is built-in

Console Experience

Rich terminal UI

Clear workflow lifecycle logging

Markdown-rendered agent outputs

Tool usage visibility

Final output panel

Designed for debuggability and evaluation clarity.

How to Run

Install Dependencies

pip install -r requirements.txt


Configure Environment
Create a .env file if using hosted models:

OPENAI_API_KEY=...
GOOGLE_API_KEY=...
GROQ_API_KEY=...


(Optional: run Ollama locally)

Run the Engine

python main.py config.yaml


Example configs are in:

root directory

examples/

example/

Why This Design Works
Aspect	Result
Declarative Spec	Clear, readable, auditable
Execution Semantics	Deterministic and explicit
Extensibility	Tools, memory, providers
Feasibility	Fully implemented, runnable
Cognitive Load	Low for users, high power
Conclusion

This project demonstrates that multi-agent orchestration does not need to be code-heavy or complex.
By treating agent collaboration as configuration, we achieve:

Faster prototyping

Better readability

Stronger guarantees

Lower barrier to entry

This engine serves as a foundation for future extensions such as DAG workflows, remote execution, or plugin ecosystems — without redesigning the core.