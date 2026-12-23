"""What the simulator says in the four extra shorts (episodes/extra.py). Her voice is made by computer_voice.py: free, no credits, no narrator needed.

python computer_voice.py <folder with the Kokoro files> <out folder> extra_lines        | marks a cut, so every pause can be timed to the picture
"""
SAY = dict(
    # 1. how many lanes?
    a_who="This is Hamada. | He wants koshary.", a_there="The koshary | is over there.", a_day="Day one.", a_prac="So he practiced.", a_prac2="For ten days.",
    a_1="One lane.", a_3="Three.", a_5="Five. | That is all he ever practiced.", a_so="So.", a_8="Eight.", a_10="Ten.", a_left="Wait.", a_closed="Closed.",
    # 2. pick a Hamada
    b_who="Six Hamadas. | One bowl of koshary. | Pick one.", b_go="Go.", b_x1="Goodbye, one.", b_x2="Two is out.", b_x3="Goodbye, three.", b_x4="Four is out.", b_x5="Goodbye, five.", b_x6="Six is out.", b_also="Also out.",
    b_same="Fun fact. | They all have the same brain.", b_diff="The only difference is where they stood.", b_did="Who did you pick?",
    # 3. ten days of practice
    c_who="This is Hamada. | He has ten days to learn this road.", c_0="Day zero.", c_1="Day one. | He has discovered fear.", c_2="Day two. | He quits.", c_3="Day three. | Something clicked.", c_more="So we gave him seven more days.", c_10="Day ten.",
    c_same="Basically the same.", c_plateau="Scientists call this | a plateau.", c_gym="Everyone else calls it | the gym.",
    # 4. on his phone
    d_who="This is Hamada. | He can cross a street in Cairo.", d_some="Sometimes.", d_phone="So we gave him a phone.", d_sees="Normally, | his brain sees this.", d_blind="With the phone...", d_blind2="it sees this.", d_lovely="Lovely day.",
    d_four="Eyes open: | one in four.", d_fourteen="On his phone: one in fourteen.", d_one="Including this guy.", d_never="He never looked up.",
)
# how it is written, and how it has to be spelled to be pronounced well
SPOKEN = dict(a_who="This is Hamada. He wants koshari.", a_there="The koshari... is over there.", b_who="Six Hamadas. One bowl of koshari. Pick one.")
