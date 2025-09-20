import json
import os

from openai import OpenAI
from sqlite import LogDatabase

class LogAnalyzer:
    def __init__(self, log_database:LogDatabase):
        """
        Initialize log database and OpenAI API.
        """
        self.total_llm_calls = 0
        self.client = OpenAI(api_key=os.environ.get("LLM_API_KEY"), base_url="https://api.perplexity.ai")
        self.log_database = log_database
        self.table_scheme = log_database.get_table_schema_with_indexes('logs')
        self.table_def = (
            json.dumps(self.table_scheme, indent=2)
            if isinstance(self.table_scheme, (dict, list))
            else str(self.table_scheme)
        )

    def analyse(self, user_prompt):
        context = None
        db_information = None
        all_db_calls = []
        i = 0
        try:
            while i < 5:
                i = i + 1
                llm_response = self.call_llm(user_prompt, context, db_information, all_db_calls)
                if llm_response['final_response_ready']:
                    self.total_llm_calls = self.total_llm_calls + i
                    return {
                        "response": llm_response['highlighted_logs'],
                        "no_of_llm_calls": i,
                        "total_llm_calls": self.total_llm_calls
                    }
                if llm_response['query_db']:
                    db_information = self.log_database.query(llm_response['query'])
                    all_db_calls.append(llm_response['query'])
                context = llm_response['future_context']
            return {
                "response": "It got too costly",
                "no_of_llm_calls": i,
                "total_llm_calls": self.total_llm_calls
            }
        except Exception as e:
            return {
                "response": f"Getting error {e}",
                "no_of_llm_calls": i,
                "total_llm_calls": self.total_llm_calls,
                "key": os.environ.get("LLM_API_KEY")
            }

    def call_llm(self, user_prompt, all_context, db_information, all_db_calls):
        llm_prompt = f"""
        You are a **log analyser agent**.
        
        Context:
        - Customer servers generate logs stored in a SQLite DB.
        - Logs table definition and indexes: {self.table_def}
        
        Each turn you receive:
        - prompt (user's natural language): {user_prompt}
        - all context from your *previous* analysis done by you: {all_context}
        - all_db_calls: {all_db_calls} the complete list of **SQL queries you (the agent)** have executed so far in this session, not the user. 
          This list is provided so that **you** can remember what you've already tried, avoid repeating it, and improve your analysis.
        - db_information from the *last* SQL you executed: {db_information}
        
        Your task:
        Analyse the user prompt and highlight relevant logs or, if you cannot, clearly explain why (e.g. no data, 
        invalid service name, etc.).
        
        Process:
        1. Use prompt, context, db_information and all_db_calls to decide next action.
        2. The user may make typos; you may query metadata (like DISTINCT service_name) to correct filters.
        3. Treat all_db_calls as your own history, not the user’s. Use it to avoid repeating essentially the same SQL or getting stuck.
           If your past queries have already returned nothing and new queries would be similar, stop early 
           and set final_response_ready=true with a clear explanation. For example user might have given
           some timestamp for which you can't find anything in DB.
        4. Output JSON strictly in this format:
        {{
          "query_db": true/false,
          "query": "",  # SQL to execute if query_db=true
          "future_context": "",  # narrative of next step or explanation
          "final_response_ready": true/false,
          "highlighted_logs": [logjson1, logjson2, ...]  # array of logs or an explanatory message if no logs
        }}
        
        Rules:
        - final_response_ready=true means we immediately return highlighted_logs/future_context to the user.
        - final_response_ready=false and query_db=true means we run your SQL and return the results as db_information.
        - final_response_ready=false and query_db=false means we only return your future_context in the next call.
        
        Guidelines:
        1. Limit log fetch to at most 10 rows at a time.
        2. Prefer fetching metadata first to validate filters.
        3. Use all_db_calls to detect your own repetition and break out early with a final response if needed.
        4. highlighted_logs may contain either matching log JSONs or a single JSON object describing why nothing was found.
        5. Return a valid JSON object only. Do not include comments or trailing commas. If you want to omit items, omit them completely.
        """

        response = self.client.chat.completions.create(
            model="sonar",
            messages=[{"role": "user", "content": llm_prompt}],
            temperature=0.2
        )
        raw_text = response.choices[0].message.content
        try:
            parsed = json.loads(raw_text)
        except json.JSONDecodeError:
            parsed = {"error": "Could not parse model response as JSON", "raw": raw_text}

        return parsed