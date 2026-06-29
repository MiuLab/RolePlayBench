# Acquiring personality of characters from RoleAgentBench
uv run python ./run_experiments_RoleAgentBench.py --questionnaire BFI --eval_method self_report --eval_llm gemini-2.5-flash --agent_llm gemini-2.5-flash
uv run python ./run_experiments_RoleAgentBench.py --questionnaire 16Personalities --eval_method self_report --eval_llm gemini-2.5-flash --agent_llm gemini-2.5-flash
uv run python ./run_experiments_RoleAgentBench.py --questionnaire BFI --eval_method expert_rating --eval_llm gemini-2.5-flash --agent_llm gemini-2.5-flash
uv run python ./run_experiments_RoleAgentBench.py --questionnaire 16Personalities --eval_method expert_rating --eval_llm gemini-2.5-flash --agent_llm gemini-2.5-flash

# Acquiring personality of characters from CharacterEval
uv run python ./run_experiments_characterEval.py --questionnaire BFI --eval_method self_report --eval_llm gemini-2.5-flash --agent_llm gemini-2.5-flash
uv run python ./run_experiments_characterEval.py --questionnaire 16Personalities --eval_method self_report --eval_llm gemini-2.5-flash --agent_llm gemini-2.5-flash
uv run python ./run_experiments_characterEval.py --questionnaire BFI --eval_method expert_rating --eval_llm gemini-2.5-flash --agent_llm gemini-2.5-flash
uv run python ./run_experiments_characterEval.py --questionnaire 16Personalities --eval_method expert_rating --eval_llm gemini-2.5-flash --agent_llm gemini-2.5-flash