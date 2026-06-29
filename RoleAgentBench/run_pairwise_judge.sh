# -------------------non-anonymous vs. anonymous-------------------------------------------------------------
# anonymous settings first
uv run python cal_win_rate_with_original_shift.py --condition original --task summary --anonymous yes --model gpt-4o --who_first condition
uv run python cal_win_rate_with_original_shift.py --condition original --task general_response --anonymous yes --model gpt-4o --who_first condition

# non-anonymous settings first
uv run python cal_win_rate_with_original_shift.py --condition original --task summary --anonymous yes --model gpt-4o --who_first original
uv run python cal_win_rate_with_original_shift.py --condition original --task general_response --anonymous yes --model gpt-4o --who_first original



#---------------------anonymous original vs. anonymous w/ personality----------------------------------------
# w/ personality settings first
uv run python cal_win_rate_with_original_shift.py --condition MBTI_selfReport --task summary --anonymous yes --model gpt-4o --who_first condition
uv run python cal_win_rate_with_original_shift.py --condition MBTI_selfReport --task general_response --anonymous yes --model gpt-4o --who_first condition
uv run python cal_win_rate_with_original_shift.py --condition MBTI_interview --task summary --anonymous yes --model gpt-4o --who_first condition
uv run python cal_win_rate_with_original_shift.py --condition MBTI_interview --task general_response --anonymous yes --model gpt-4o --who_first condition
uv run python cal_win_rate_with_original_shift.py --condition MBTI_pdb --task summary --anonymous yes --model gpt-4o --who_first condition
uv run python cal_win_rate_with_original_shift.py --condition MBTI_pdb --task general_response --anonymous yes --model gpt-4o --who_first condition

# original first
uv run python cal_win_rate_with_original_shift.py --condition MBTI_selfReport --task summary --anonymous yes --model gpt-4o --who_first original
uv run python cal_win_rate_with_original_shift.py --condition MBTI_selfReport --task general_response --anonymous yes --model gpt-4o --who_first original
uv run python cal_win_rate_with_original_shift.py --condition MBTI_interview --task summary --anonymous yes --model gpt-4o --who_first original
uv run python cal_win_rate_with_original_shift.py --condition MBTI_interview --task general_response --anonymous yes --model gpt-4o --who_first original
uv run python cal_win_rate_with_original_shift.py --condition MBTI_pdb --task summary --anonymous yes --model gpt-4o --who_first original
uv run python cal_win_rate_with_original_shift.py --condition MBTI_pdb --task general_response --anonymous yes --model gpt-4o --who_first original



