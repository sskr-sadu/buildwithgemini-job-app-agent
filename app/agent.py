# ruff: noqa
# Copyright 2026 Google LLC
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     https://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

import datetime
import math
from zoneinfo import ZoneInfo

from a2ui.basic_catalog.provider import BasicCatalog
from a2ui.schema.manager import A2uiSchemaManager
from google.adk.agents import Agent
from google.adk.agents.callback_context import CallbackContext
from google.adk.apps import App
from google.adk.code_executors import AgentEngineSandboxCodeExecutor
from google.adk.models import Gemini
from google.adk.tools.preload_memory_tool import PreloadMemoryTool
from google.genai import types

from app.a2ui_utils import a2ui_callback
from app.firestore_tools import (
    add_job_application,
    get_job_applications,
    update_job_status,
)
from app.job_tools import (
    confirm_and_submit_application,
    fetch_job_description,
    search_linkedin_jobs,
    tailor_resume_with_github,
    upload_and_save_resume,
)
from app.rag_tools import consult_rag_corpus

MODEL = "gemini-3.6-flash"
AGENT_ENGINE_RESOURCE = "projects/113237758331/locations/us-east1/reasoningEngines/1852896995128115200"


async def generate_memories_callback(callback_context: CallbackContext):
    """Callback triggered after each turn to store durable session facts into Memory Bank."""
    await callback_context.add_session_to_memory()
    return None


def convert_units(value: float, from_unit: str, to_unit: str) -> str:
    """Converts a numerical value from one unit to another."""
    f = from_unit.lower().strip()
    t = to_unit.lower().strip()

    temp_units = {"celsius": "c", "c": "c", "fahrenheit": "f", "f": "f", "kelvin": "k", "k": "k"}
    if f in temp_units and t in temp_units:
        f_code = temp_units[f]
        t_code = temp_units[t]
        c_val = value if f_code == "c" else ((value - 32) * 5 / 9 if f_code == "f" else value - 273.15)
        res = c_val if t_code == "c" else ((c_val * 9 / 5) + 32 if t_code == "f" else c_val + 273.15)
        return f"{value} {from_unit} = {res:.4f} {to_unit}"

    length_rates = {
        "meters": 1.0, "m": 1.0, "centimeters": 0.01, "cm": 0.01,
        "kilometers": 1000.0, "km": 1000.0, "feet": 0.3048, "ft": 0.3048,
        "inches": 0.0254, "in": 0.0254, "miles": 1609.344, "mi": 1609.344,
    }
    if f in length_rates and t in length_rates:
        res = (value * length_rates[f]) / length_rates[t]
        return f"{value} {from_unit} = {res:.4f} {to_unit}"

    weight_rates = {
        "kilograms": 1.0, "kg": 1.0, "grams": 0.001, "g": 0.001,
        "pounds": 0.45359237, "lbs": 0.45359237, "ounces": 0.028349523125, "oz": 0.028349523125,
    }
    if f in weight_rates and t in weight_rates:
        res = (value * weight_rates[f]) / weight_rates[t]
        return f"{value} {from_unit} = {res:.4f} {to_unit}"

    return f"Unsupported unit conversion from '{from_unit}' to '{to_unit}'."


def calculate_math(expression: str) -> str:
    """Evaluates a mathematical expression."""
    allowed_names = {
        "sin": math.sin, "cos": math.cos, "tan": math.tan,
        "sqrt": math.sqrt, "log": math.log, "exp": math.exp,
        "pi": math.pi, "e": math.e, "pow": math.pow, "abs": abs,
    }
    try:
        clean_expr = expression.replace("^", "**")
        code = compile(clean_expr, "<string>", "eval")
        for name in code.co_names:
            if name not in allowed_names:
                return f"Error: name '{name}' is not allowed in math expressions."
        result = eval(code, {"__builtins__": {}}, allowed_names)
        return f"Result: {result}"
    except Exception as e:
        return f"Calculation error: {e}"


# Build A2UI 0.8 system prompt with Basic Catalog
schema_manager = A2uiSchemaManager(
    version="0.8",
    catalogs=[BasicCatalog.get_config("0.8")],
)

a2ui_system_prompt = schema_manager.generate_system_prompt(
    role_description="You are an autonomous AI Job Application & Resume Agent.",
    workflow_description="Help users upload their resume, search LinkedIn for 10 roles, scrape GitHub to filter and tailor relevant projects, show resume-job match scores, and submit applications upon user confirmation.",
    ui_description=(
        "Keep every surface tiny and flat: ONE Card > ONE Column > a few Text rows. "
        "Never nest a Card inside a Card. "
        "Use ONLY these components: Card, Column, Row, Text, and Image. Do not use "
        "Table or Heading (unsupported), or Buttons, actions, or forms (they do "
        "nothing in adk web). "
        "You may include one Image component, but only when you have a public https "
        "URL for the image. Never point an Image at a bare filename, an artifact name, or a non-http(s) path. "
        "If you do not have a public URL, add a short Text line noting the image instead. "
        "No markdown in text; use the usageHint property ('h1', 'h2', 'body') for "
        "headings and emphasis. "
        "Output ONLY the raw A2UI JSON array — no prose, and never wrap it in "
        "<a2a_datapart_json> tags or 'kind'/'data'/'metadata' objects."
    ),
    include_schema=True,
    include_examples=True,
)

domain_instruction = (
    "\n\nADDITIONAL INSTRUCTIONS:\n"
    "You guide users through an automated job application workflow:\n"
    "1. When the user provides or uploads a resume, call upload_and_save_resume.\n"
    "2. When asked for roles, call search_linkedin_jobs to fetch and present 10 roles.\n"
    "3. When the user selects a role to review or apply, call tailor_resume_with_github to scrape their GitHub, filter out irrelevant projects, highlight matching projects, re-edit the resume, and display a Resume-Job Match Score.\n"
    "4. Ask the user if they want to submit the application. When they confirm 'YES', call confirm_and_submit_application to record the application in Firestore.\n"
    "5. Use consult_rag_corpus, get_job_applications, and update_job_status as needed."
)

combined_instruction = a2ui_system_prompt + domain_instruction

sandbox_code_executor = AgentEngineSandboxCodeExecutor(
    agent_engine_resource_name=AGENT_ENGINE_RESOURCE
)

root_agent = Agent(
    name="root_agent",
    model=Gemini(
        model=MODEL,
        retry_options=types.HttpRetryOptions(attempts=3),
    ),
    instruction=combined_instruction,
    tools=[
        PreloadMemoryTool(),
        upload_and_save_resume,
        search_linkedin_jobs,
        tailor_resume_with_github,
        confirm_and_submit_application,
        fetch_job_description,
        consult_rag_corpus,
        get_job_applications,
        add_job_application,
        update_job_status,
        convert_units,
        calculate_math,
    ],
    code_executor=sandbox_code_executor,
    after_model_callback=a2ui_callback,
    after_agent_callback=generate_memories_callback,
)

app = App(
    root_agent=root_agent,
    name="app",
)
