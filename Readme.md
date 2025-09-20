## Run Instructions
1. I have used perplexity here. Didn't make the code modular enough to support any LLM agent.
2. Put your API key in docker-compose.yml line 9
3. Run - docker compose up --build
4. You FE server would be accessible in local - localhost:3000
5. You access BE also on localhost:8000
6. Try this to check if BE is running ```curl --location 'localhost:8000' \
--data ''```

## Approach
1. I am using a SQLite server to save the logs in a table.
2. Have created separate columns for fields and indexed them - timestamp, service_name, service_version, pod_name, span_id, trace_id.
3. The indexing, choice of DB and other things about storage can be discussed in detail. What I have done is very crude.
4. LLM analysis - Each user prompt is combined with: Previous analysis context, History of SQL queries executed (all_db_calls),
Results from the last executed query (db_information).
5. The LLM decides whether to Query the database for relevant logs or Return highlighted logs immediately or Explain why no logs match (e.g., invalid filters, no data). Its an iterative Process. 
6. Fetch limited rows (max 10 at a time) to avoid overwhelming responses. 
7. Validate filters using metadata (like DISTINCT service_name). Avoid repeating past queries 
8. The LLM always outputs a JSON object specifying: Whether to query the DB, The SQL query to execute (if needed), Updated context for future steps, Highlighted logs or explanation if no logs are found
9. Error Handling & Early Exit: If similar queries have already returned no results, the LLM stops early and provides a clear explanation ensuring the user always gets actionable information
