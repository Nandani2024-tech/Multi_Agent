import json
import re
import ast
from src.schema import AgentConfig
from src.engine.llm import llm_engine 
from src.interface.tools import ToolRegistry
from src.interface.console import ui

class AgentRunner:
    
    @classmethod
    def register_agents(cls, agents_map):
        cls.agents_registry = agents_map


    @staticmethod
    def run(agent: AgentConfig, context: str, task_input: str) -> str:
        
        # 1. SETUP
        tool_names = agent.tools or []
        # If the agent has sub-agents, we allow the 'delegate' tool automatically
        if agent.sub_agents:
            tool_names.append("delegate")

        base_system_prompt = (
            f"You are {agent.role}. Goal: {agent.goal}.\n"
            f"Instructions: {agent.instructions}\n"
        )
        
        # Prompt for first pass (Tools allowed)
        tool_mode_prompt = base_system_prompt + (
            f"Available Tools: {json.dumps(tool_names)}\n"
            "CRITICAL RULES:\n"
            "1. If you need a tool, output valid JSON ONLY: {\"tool\": \"name\", \"args\": {...}}\n"
            "2. If you do NOT need a tool, just write the answer in plain text.\n"
        )

        user_msg = f"Context: {context}\nTask: {task_input}"

        # 2. MODEL SELECTION
        primary_model = getattr(agent, "model", "ollama/llama3.2")
        fallback_model = "ollama/llama3.2" 
        active_model = primary_model

        ui.log_agent_start(agent.id, agent.role)

        # 3. FIRST PASS: THINKING
        response = ""
        try:
            response = llm_engine.call(tool_mode_prompt, user_msg, model_str=active_model)
            if "Error:" in response: 
                raise Exception(response)
        except Exception as e:
            ui.stream_output(agent.id, f"⚠️ Primary '{active_model}' failed. Switching to fallback.")
            active_model = fallback_model
            try:
                response = llm_engine.call(tool_mode_prompt, user_msg, model_str=active_model)
            except Exception as e2:
                return f"❌ System Failure: {str(e2)}"

        # 4. TOOL DETECTION & EXECUTION
        tool_call = AgentRunner._extract_json(response)

        # Check for Valid Tool
        if tool_call and isinstance(tool_call, dict) and "tool" in tool_call:
            t_name = tool_call.get("tool")
            t_args = tool_call.get("args", {})
            
            ui.log_tool_use(t_name, str(t_args))
            
            tool_result = ""
            
            # --- HANDLE DELEGATION ---
            if t_name == "delegate":
                target_agent_id = t_args.get("agent_id")
                sub_task = t_args.get("task")

                if target_agent_id not in AgentRunner.agents_registry:
                    tool_result = f"Error: Agent '{target_agent_id}' not found."
                else:
                    sub_agent = AgentRunner.agents_registry[target_agent_id]

                    ui.stream_output(agent.id, f"👉 Delegating task to '{target_agent_id}'")

                    tool_result = AgentRunner.run(
                        agent=sub_agent,
                        context=context,
                        task_input=sub_task
                    )
            
            # --- HANDLE STANDARD TOOLS ---
            elif t_name in tool_names:
                try:
                    tool_result = ToolRegistry.execute(t_name, **t_args)
                except Exception as e:
                    tool_result = f"Tool Error: {e}"
            else:
                 tool_result = f"Error: Tool '{t_name}' forbidden."

            # Log result snippet
            ui.log_tool_result(str(tool_result)[:200] + "...") 

            # 5. FINAL SYNTHESIS (Disable Tools)
            final_system_prompt = base_system_prompt + "\nIMPORTANT: Do NOT use any tools now. Analyze the previous tool output and give a clear text answer."
            
            final_user_msg = (
                f"Original Task: {task_input}\n"
                f"Tool Result: {tool_result}\n"
                "Provide the final answer in natural language."
            )
            
            final_response = llm_engine.call(final_system_prompt, final_user_msg, model_str=active_model)
            
            ui.stream_output(agent.id, final_response)
            return final_response
            
        else:
            # No valid tool call found (or just plain text), return response as is
            ui.stream_output(agent.id, response)
            return response

    @staticmethod
    def _extract_json(text: str):
        """
        Robust JSON extractor.
        """
        if not text: return None

        # 1. Try pure JSON
        try: return json.loads(text)
        except: pass
        
        # 2. Regex for code blocks or braces
        try:
            # Look for ```json ... ``` blocks first
            code_block = re.search(r'```json\s*(\{.*?\})\s*```', text, re.DOTALL)
            if code_block: return json.loads(code_block.group(1))
            
            # Look for raw {...}
            match = re.search(r'\{.*\}', text, re.DOTALL)
            if match: return json.loads(match.group(0))
        except: pass
        
        # 3. Last Resort: Python Eval (handles single quotes vs double quotes)
        try:
            if match:
                return ast.literal_eval(match.group(0))
        except: pass
            
        return None