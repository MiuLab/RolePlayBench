# for non-anonymous evaluation, we only evaluate the original condition, as the other conditions are designed for anonymous evaluation
uv run python get_response.py --model gpt-4o --condition original --language zh --agent_type CharacterEval


# for anonymous evaluation, we evaluate all conditions
uv run python get_response_anonymous.py --model gpt-4o --condition original --language zh --agent_type CharacterEval
uv run python get_response_anonymous.py --model gpt-4o --condition MBTI_selfReport --language zh --agent_type CharacterEval
uv run python get_response_anonymous.py --model gpt-4o --condition MBTI_interview --language zh --agent_type CharacterEval
uv run python get_response_anonymous.py --model gpt-4o --condition MBTI_pdb --language zh --agent_type CharacterEval