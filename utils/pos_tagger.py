"""
pos_tagger.py
─────────────
Tries NLTK (averaged_perceptron_tagger) first — most accurate.
Falls back to a comprehensive rule-based tagger if NLTK is unavailable.
The rule-based tagger uses Penn Treebank tags and covers contractions,
morphological suffixes, closed-class words, and contextual heuristics.
"""
import functools
import re

# ── Penn Treebank tag metadata ────────────────────────────────────────────────
TAG_INFO = {
    "CC":   ("Coord. Conjunction",   "Function", "#F06292"),
    "CD":   ("Cardinal Number",      "Other",    "#90A4AE"),
    "DT":   ("Determiner",           "Function", "#64B5F6"),
    "EX":   ("Existential 'there'",  "Function", "#64B5F6"),
    "FW":   ("Foreign Word",         "Other",    "#90A4AE"),
    "IN":   ("Preposition/Subconj",  "Function", "#FFD54F"),
    "JJ":   ("Adjective",            "Content",  "#BA68C8"),
    "JJR":  ("Adjective Compar.",    "Content",  "#BA68C8"),
    "JJS":  ("Adjective Superl.",    "Content",  "#BA68C8"),
    "MD":   ("Modal",                "Function", "#4DB6AC"),
    "NN":   ("Noun (singular)",      "Content",  "#81C784"),
    "NNS":  ("Noun (plural)",        "Content",  "#81C784"),
    "NNP":  ("Proper Noun",          "Content",  "#A5D6A7"),
    "NNPS": ("Proper Noun (plur.)",  "Content",  "#A5D6A7"),
    "POS":  ("Possessive Ending",    "Function", "#F06292"),
    "PRP":  ("Personal Pronoun",     "Function", "#F06292"),
    "PRP$": ("Possessive Pronoun",   "Function", "#F06292"),
    "RB":   ("Adverb",               "Content",  "#4DD0E1"),
    "RBR":  ("Adverb (compar.)",     "Content",  "#4DD0E1"),
    "RBS":  ("Adverb (superl.)",     "Content",  "#4DD0E1"),
    "RP":   ("Particle",             "Function", "#FFD54F"),
    "TO":   ("'to'",                 "Function", "#FFD54F"),
    "UH":   ("Interjection",         "Other",    "#FF8A65"),
    "VB":   ("Verb (base form)",     "Content",  "#FF8A65"),
    "VBD":  ("Verb (past tense)",    "Content",  "#FF8A65"),
    "VBG":  ("Verb (-ing form)",     "Content",  "#FF8A65"),
    "VBN":  ("Verb (past part.)",    "Content",  "#FF8A65"),
    "VBP":  ("Verb (non-3sg pres.)", "Content",  "#FF8A65"),
    "VBZ":  ("Verb (3sg pres.)",     "Content",  "#FF8A65"),
    "WDT":  ("Wh-Determiner",        "Function", "#64B5F6"),
    "WP":   ("Wh-Pronoun",           "Function", "#F06292"),
    "WP$":  ("Poss. Wh-Pronoun",     "Function", "#F06292"),
    "WRB":  ("Wh-Adverb",            "Function", "#4DD0E1"),
    ".":    ("Sentence Punct.",      "Punct",    "#9E9E9E"),
    ",":    ("Comma",                "Punct",    "#9E9E9E"),
    ":":    ("Colon/Semicolon",      "Punct",    "#9E9E9E"),
}

def get_tag_color(tag):       return TAG_INFO.get(tag, ("Unknown","Other","#9E9E9E"))[2]
def get_tag_description(tag): return TAG_INFO.get(tag, ("Unknown","Other","#9E9E9E"))[0]
def get_tag_category(tag):    return TAG_INFO.get(tag, ("Unknown","Other","#9E9E9E"))[1]


# ─────────────────────────────────────────────────────────────────────────────
# CLOSED-CLASS WORD LISTS  (comprehensive)
# ─────────────────────────────────────────────────────────────────────────────
_DET = {
    'the','a','an','this','that','these','those','every','each','some','any',
    'no','both','all','few','many','much','more','most','other','another','such',
    'enough','either','neither','half','several','least','less','little',
    'my','your','his','her','its','our','their','whose',
}
_MODALS = {
    'can','could','will','would','shall','should','may','might','must','ought',
    'dare','need','used',
}
_PREPS = {
    'aboard','about','above','across','after','against','along','amid','among',
    'around','at','atop','before','behind','below','beneath','beside','besides',
    'between','beyond','but','by','concerning','considering','despite','down',
    'during','except','for','from','in','inside','into','like','minus','near',
    'next','of','off','on','onto','opposite','out','outside','over','past','per',
    'plus','regarding','round','since','than','through','throughout','till','to',
    'toward','towards','under','underneath','unlike','until','unto','up','upon',
    'versus','via','with','within','without','worth','according','ahead','apart',
    'aside','because','instead','due','next','prior','subsequent',
}
_COORD = {'and','but','or','nor','for','yet','so'}
_SUB_CONJ = {
    'although','as','because','before','even','if','once','since','so','than',
    'that','though','unless','until','when','where','whereas','whether','while',
    'after','till','lest','provided','assuming','given','except','in','despite',
}
_PERS_PRON = {
    'i','me','we','us','you','he','him','she','her','it','they','them',
    'myself','yourself','himself','herself','itself','ourselves','themselves',
    'who','whom','whoever','whomever','what','whatever','which','whichever',
    'one',
}
_POSS_PRON = {'my','your','his','its','our','their','whose','mine','yours','hers','ours','theirs'}
_WH_ADV  = {'where','when','why','how','wherever','whenever','however','whereby','whereupon'}
_WH_PRON = {'who','whom','whoever','whomever'}
_WH_DET  = {'which','what','whatever','whichever','whose'}
_ADVS = {
    'aboard','about','above','abroad','accordingly','actually','after','again',
    'ago','ahead','almost','already','also','always','anywhere','apart','around',
    'aside','away','back','barely','basically','below','besides','both','broadly',
    'carefully','certainly','clearly','closely','completely','consequently',
    'currently','deeply','definitely','directly','down','early','easily','else',
    'enough','entirely','equally','especially','even','eventually','ever','exactly',
    'fairly','far','fast','finally','first','forth','forward','frequently','fully',
    'generally','greatly','hard','hardly','here','highly','home','hopefully',
    'however','immediately','indeed','instead','just','largely','lately','least',
    'likely','literally','long','loudly','mainly','maybe','merely','mostly',
    'much','nearly','never','normally','not','now','occasionally','off','often',
    'once','only','openly','otherwise','out','overall','particularly','perhaps',
    'plainly','possibly','previously','probably','quickly','quietly','quite',
    'rather','really','recently','right','roughly','sadly','scarcely','seriously',
    'shortly','simply','slightly','slowly','so','somehow','sometimes','soon',
    'specially','still','strongly','suddenly','surely','surprisingly','then',
    'there','therefore','thoroughly','thus','today','together','tomorrow','too',
    'totally','truly','twice','typically','ultimately','up','usually','very',
    'virtually','well','wholly','widely','yet',
}
_BE = {'be','am','is','are','was','were','been','being'}
_HAVE = {'have','has','had','having'}
_DO   = {'do','does','did','doing'}

# Verbs that appear in text generators / NLP corpora
_COMMON_VB = {
    'go','get','make','take','come','see','know','think','look','want','give',
    'use','find','tell','ask','seem','feel','try','leave','call','keep','let',
    'begin','show','hear','play','run','move','live','hold','bring','happen',
    'write','sit','stand','lose','pay','meet','include','continue','learn',
    'change','lead','understand','watch','follow','stop','create','speak','read',
    'spend','grow','open','walk','win','offer','buy','wait','serve','die','send',
    'expect','build','stay','fall','cut','reach','kill','remain','suggest','eat',
    'sleep','jump','bark','chase','climb','hide','sat','ate','ran','barked',
    'chased','climbed','hid','slept','jumped',
    # Additional common verbs
    'sell','sells','sold','selling',
    'love','loves','loved','loving',
    'hate','hates','hated','hating',
    'hit','hits','hit','hitting',
    'put','puts','put','putting',
    'cut','cuts','cut','cutting',
    'set','sets','set','setting',
    'let','lets','let','letting',
    'say','says','said','saying',
    'come','comes','came','coming',
    'know','knows','knew','knowing',
    'think','thinks','thought','thinking',
    'see','sees','saw','seen','seeing',
    'give','gives','gave','given','giving',
    'take','takes','took','taken','taking',
    'find','finds','found','finding',
    'tell','tells','told','telling',
    'show','shows','showed','shown','showing',
    'hear','hears','heard','hearing',
    'feel','feels','felt','feeling',
    'help','helps','helped','helping',
    'turn','turns','turned','turning',
    'start','starts','started','starting',
    'bring','brings','brought','bringing',
    'mean','means','meant','meaning',
    'keep','keeps','kept','keeping',
    'begin','begins','began','begun','beginning',
    'seem','seems','seemed','seeming',
    'leave','leaves','left','leaving',
    'call','calls','called','calling',
    'ask','asks','asked','asking',
    'need','needs','needed','needing',
    'want','wants','wanted','wanting',
    'use','uses','used','using',
    # NLP / ML verbs
    'train','test','predict','classify','encode','decode','embed','generate',
    'tokenize','parse','tag','label','annotate','evaluate','compute','process',
    'model','estimate','calculate','optimize','converge','sample','iterate',
    # Irregular past tenses
    'bought','thought','caught','taught','fought','brought','sought',
    'wrote','read','spoke','broke','chose','drove','flew','knew',
    'grew','threw','drew','blew','ran','came','saw','gave','took',
    'made','went','got','put','set','let','cut','hit','hurt','cost',
    'built','felt','kept','left','lost','met','sent','sat','slept',
    'stood','told','won','wore','understood','found','heard',
}

_ADJ = {
    'able','accurate','active','actual','additional','adequate','adjacent',
    'aggressive','ancient','angry','anxious','apparent','appropriate','aware',
    'basic','beautiful','best','better','big','black','blue','bold','brave',
    'bright','broad','brown','calm','careful','certain','cheap','clean','clear',
    'clever','close','cold','colorful','common','complete','complex','cool',
    'correct','curious','cute','dark','deep','dense','different','difficult',
    'direct','distinct','distant','diverse','dull','easy','effective','efficient',
    'empty','entire','equal','essential','evil','excellent','expert','explicit',
    'extreme','fair','familiar','famous','fast','fat','final','fine','first',
    'fixed','flat','flexible','former','fragile','free','frequent','friendly',
    'full','funny','gentle','golden','good','grand','great','green','grey',
    'gross','happy','hard','heavy','helpful','hidden','high','historical',
    'honest','huge','human','ideal','identical','important','independent',
    'initial','inner','intelligent','intense','internal','invisible','keen',
    'large','late','lazy','light','likely','limited','local','logical','long',
    'loud','low','main','major','massive','mature','medical','mental','mild',
    'minor','modern','multiple','narrow','natural','necessary','nice','normal',
    'obvious','old','open','original','outer','particular','passive','popular',
    'possible','powerful','precise','private','proper','pure','quick','quiet',
    'rare','raw','ready','real','recent','red','regular','relative','relevant',
    'rich','right','rough','round','royal','sad','safe','serious','several',
    'sharp','short','significant','similar','simple','skilled','slow','small',
    'smooth','soft','solid','special','steady','steep','strange','strict','strong',
    'sudden','sweet','tall','thin','total','traditional','typical','useful',
    'usual','vast','virtual','visible','warm','weak','white','wide','wild',
    'wise','yellow','young',
    # NLP / technical adjectives
    'probabilistic','stochastic','sequential','conditional','marginal',
    'ergodic','irreducible','aperiodic','recurrent','transient','absorbing',
    'hidden','observed','latent','supervised','unsupervised','trained',
    'bigram','unigram','trigram','sparse','dense','symmetric','asymmetric',
}


# ─────────────────────────────────────────────────────────────────────────────
# RULE-BASED TAGGER
# ─────────────────────────────────────────────────────────────────────────────
def _tag_token(word: str, orig: str, prev_tag: str | None, next_word: str | None) -> str:
    w = word  # already lowercased

    # ── Punctuation ──────────────────────────────────────────────────────────
    if w in {'.','!','?'}:          return '.'
    if w == ',':                    return ','
    if w in {';',':','--','…','...','-'}:  return ':'
    if w in {'"',"'","``","''"}:   return "''"
    if w in {'(','{','[','-lrb-'}:  return '-LRB-'
    if w in {')','}',']','-rrb-'}:  return '-RRB-'

    # ── Numbers ──────────────────────────────────────────────────────────────
    clean = w.replace(',','').replace('.','').replace('%','')
    if clean.lstrip('-').isdigit():  return 'CD'

    # ── Contractions ─────────────────────────────────────────────────────────
    if w == "n't" or w == "not":    return 'RB'
    if w.endswith("n't"):           return 'RB'
    if w.endswith("'s"):
        base = w[:-2]
        if base in {'it','that','there','here','what','he','she','who'}:
            return 'VBZ'   # it's / he's / she's / that's = is/has
        return 'POS'
    if w.endswith("'re"):  return 'VBP'
    if w.endswith("'ve"):  return 'VBP'
    if w.endswith("'ll"):  return 'MD'
    if w.endswith("'d"):   return 'MD'
    if w in {"i'm","i've","i'll","i'd","we're","we've","we'll","we'd"}:
        return 'VBP' if w.endswith("'m") or w.endswith("'re") else 'MD'

    # ── Closed-class lookups ──────────────────────────────────────────────────
    if w in _MODALS:  return 'MD'

    if w in _BE:
        if w in {'was','were'}:       return 'VBD'
        if w == 'being':              return 'VBG'
        if w == 'been':               return 'VBN'
        if w in {'am','are','is'}:    return 'VBZ' if w == 'is' else 'VBP'
        return 'VB'

    if w in _HAVE:
        if w == 'had':    return 'VBD'
        if w == 'having': return 'VBG'
        if w == 'has':    return 'VBZ'
        return 'VBP'

    if w in _DO:
        if w == 'did':    return 'VBD'
        if w == 'doing':  return 'VBG'
        if w == 'does':   return 'VBZ'
        return 'VBP'

    if w == 'to':
        # "to" after modal/verb = TO; before noun/pron = IN (direction)
        if prev_tag in {'MD','VB','VBP','VBZ','VBD','VBN','VBG','RB'}:
            return 'TO'
        if next_word and next_word.lower() in _BE | _HAVE | _DO | _COMMON_VB:
            return 'TO'
        return 'IN'

    if w in _DET:       return 'DT'
    if w in _COORD:     return 'CC'
    if w in _WH_ADV:    return 'WRB'
    if w in _WH_PRON:   return 'WP'
    if w in _WH_DET:    return 'WDT'
    if w in _POSS_PRON: return 'PRP$'
    if w in _PERS_PRON: return 'PRP'
    if w in _ADVS:      return 'RB'
    # Sub-conj before DET/PRON → IN; otherwise CC
    if w in _SUB_CONJ:  return 'IN'
    if w in _PREPS:     return 'IN'

    # ── Open-class: suffix rules ──────────────────────────────────────────────
    if w.endswith('ly') and len(w) > 4:
        return 'RB'

    if w.endswith(('tion','sion','ment','ness','ity','ism','ist','ance','ence',
                   'age','ure','ture','ium','ory','ery','ary','ogy','ship',
                   'hood','dom','logy','ics','graph')) and len(w) > 5:
        return 'NNS' if w.endswith('s') and not w.endswith('ss') else 'NN'

    if w.endswith(('ful','ous','ive','al','ic','ish','able','ible','less',
                   'like','ward','wise')) and len(w) > 5:
        return 'JJ'

    if w.endswith('est') and len(w) > 5:
        return 'JJS'

    if w.endswith('er') and len(w) > 4:
        # Agent nouns: teacher, player, writer → NN
        # Comparative adjectives: bigger, faster → JJR
        if w[:-2] in _ADJ or (w[:-1] in _ADJ):  # e.g. 'large' → 'larger'
            return 'JJR'
        if w.endswith(('ter','ner','ker','ler','per','ser','zer','der','ger','ver')):
            return 'NN'   # agent nouns
        return 'JJR'

    if w.endswith('ing') and len(w) > 4:
        if prev_tag in {'VBZ','VBP','VBD','VBN','MD','TO','VB'}:
            return 'VBG'
        if prev_tag in {'DT','PRP$','JJ','IN','NN','NNS'}:
            return 'NN'   # gerund used as noun
        return 'VBG'

    if w.endswith('ed') and len(w) > 3:
        if prev_tag in {'VBZ','VBP','MD','TO','VB','VBD'}:
            return 'VBN'
        if prev_tag in {'DT','JJ','PRP$','NN','NNS'}:
            return 'JJ'    # used attributively
        return 'VBD'

    if w.endswith('en') and len(w) > 4:
        if prev_tag in {'VBZ','VBP','VBD','MD','VB','VBN'} or \
           next_word in {None,'.','!','?',','}:
            return 'VBN'

    # 3sg -s verbs (jumps, runs, eats, barks, chases…)
    if w.endswith('s') and len(w) > 3 and not w.endswith('ss'):
        base_no_s = w[:-1]
        base_no_es = w[:-2] if w.endswith('es') else w[:-1]
        if base_no_s in _COMMON_VB or base_no_es in _COMMON_VB or \
           base_no_s in _BE or base_no_s in _HAVE or base_no_s in _DO:
            return 'VBZ'
        # If prev is DT/JJ → likely plural noun
        if prev_tag in {'DT','JJ','JJR','JJS','PRP$','CD'}:
            return 'NNS'
        return 'NNS'

    # ── Word-list lookups ─────────────────────────────────────────────────────
    if w in _COMMON_VB:
        if prev_tag in {'MD','TO'}:                     return 'VB'
        if prev_tag in {'VBZ','VBP','VBD','VBN','VBG'}: return 'VB'
        if w in _COMMON_VB and w.endswith(('ed',)):    return 'VBD'
        if prev_tag in {'PRP','NNP','NN','NNS'} or \
           (next_word and next_word.lower() in _DET | _PREPS | _PERS_PRON):
            return 'VBP'
        return 'VB'

    if w in _ADJ:  return 'JJ'

    # ── Context heuristics ────────────────────────────────────────────────────
    if prev_tag in {'DT','JJ','JJR','JJS','PRP$','CD','WDT'}:
        return 'NNS' if w.endswith('s') and len(w) > 2 else 'NN'

    if prev_tag in {'MD','TO'}:  return 'VB'

    if prev_tag in {'VBZ','VBP','VBD'}:
        if next_word and next_word.lower() in _PREPS | _DET:
            return 'JJ'

    # Proper noun: starts uppercase and is not sentence-initial
    if orig[0].isupper() and prev_tag not in {None,'.','!','?',','}:
        return 'NNPS' if orig.endswith('s') else 'NNP'

    # ── Default fallback ──────────────────────────────────────────────────────
    return 'NNS' if w.endswith('s') and len(w) > 2 else 'NN'


def _rule_based_tag(tokens: list[str]) -> list[tuple[str, str]]:
    tags = []
    n = len(tokens)
    for i, tok in enumerate(tokens):
        w = tok.lower()
        prev_tag  = tags[i-1][1] if i > 0 else None
        next_word = tokens[i+1].lower() if i < n-1 else None
        tag = _tag_token(w, tok, prev_tag, next_word)
        tags.append((tok, tag))
    return tags


# ── Public API ────────────────────────────────────────────────────────────────
def pos_tag(sentence: str) -> list[tuple[str, str]]:
    """
    Tag a sentence.  Returns list of (word, PennTreebank_tag) tuples.
    Tries NLTK averaged_perceptron_tagger first; falls back to rule-based.
    """
    if not sentence.strip():
        return []

    # Basic tokenisation that handles contractions and punctuation
    tokens = re.findall(r"[A-Za-z]+(?:'[a-z]+)?|[.,!?;:]", sentence)
    if not tokens:
        tokens = sentence.split()

    if nltk_ready():
        import nltk
        try:
            tokens = nltk.word_tokenize(sentence)
        except LookupError:
            pass  # keep regex tokens
        return nltk.pos_tag(tokens)

    return _rule_based_tag(tokens)


@functools.lru_cache(maxsize=1)
def nltk_ready() -> bool:
    """True if NLTK's perceptron tagger works. Downloads missing data once per process, not per call."""
    try:
        import nltk
    except ImportError:
        return False
    # NLTK >= 3.9 renamed the resources to *_tab / *_eng; fetch whichever generation is missing
    for kind, pkg in (('tokenizers', 'punkt_tab'), ('tokenizers', 'punkt'),
                      ('taggers', 'averaged_perceptron_tagger_eng'), ('taggers', 'averaged_perceptron_tagger')):
        try:
            nltk.data.find(f'{kind}/{pkg}')
        except LookupError:
            try:
                nltk.download(pkg, quiet=True)
            except Exception:
                pass  # offline: the probe below decides
    try:
        nltk.pos_tag(['ready'])
        return True
    except Exception:
        return False


def tagger_name() -> str:
    return "NLTK averaged perceptron" if nltk_ready() else "Rule-based fallback"
