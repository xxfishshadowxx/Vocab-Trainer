# Vocab-Trainer

Aims to train user memory with vocabulary from one language to another in a manner mildly similar to the Simon color wheel game
Default setup will have Mandarin (pinyin/english alphabet) and English words, with Mandarin being the input language

example:

output > puppy
user: xiaogou
output > goat
user: shanyang
output > kitten
user: mao
output > incorrect! you are looking for: xiaomao

user: new
output > puppy
user: xiaogou
output > goat
user: shanyang
output > kitten
user: xiaomao
output > cat
user: mao


notice how above, even when the user starts a new game, the word order is the same 
it stays the same unless the user uses the reset command for a fresh order
this is to emulate the idea behind the simon color wheel game - the user can rely on short term memory to still have fun while the vocabulary slowly disseminates into their long-term memory!
Each round will have a default max of 50 cycles - if you are hitting that, you likely have all the words memorized (and 50 does not take long at all to hit if you DO have them memorized) but the user can reconfigure the max

minimum version: hardcoded vocab for 10 animals, functioning round loop, functioning reseed/reset command

stretch goals: connect this to some sort of web API, or package, or both, to make it easier to import vocabulary with little effort from the user end
i might do a web interface too, maybe with alert boxes? i like their aesthetic
