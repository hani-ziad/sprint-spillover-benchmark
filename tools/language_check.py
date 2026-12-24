import re,sys,json,collections
import language_tool_python as l
def detex(t):
    t=re.sub(r'(?<!\\)%.*','',t)
    t=re.sub(r'\\(cite|ref|label|eqref)\{[^}]*\}',lambda m:'[1]' if m.group(1)=='cite' else ('1' if m.group(1)!='label' else ''),t)
    t=re.sub(r'\$[^$]*\$','X',t)
    t=re.sub(r'\\(textbf|emph|textit|texttt|textsc|mbox|text)\{([^{}]*)\}',r'\2',t)
    t=re.sub(r'\\(textbf|emph|textit|texttt|textsc|mbox|text)\{([^{}]*)\}',r'\2',t)
    t=re.sub(r'\\IEEEPARstart\{(\w)\}\{(\w*)\}',r'\1\2',t)
    t=re.sub(r"\\'\{?(\w)\}?",r'\1',t)
    t=t.replace(r'\%','%').replace(r'\&','&').replace('~',' ').replace(r'\ ',' ').replace('``','"').replace("''",'"').replace('--','-')
    t=re.sub(r'\\(begin|end)\{[^}]*\}(\[[^\]]*\])?','',t)
    t=re.sub(r'\\(item|centering|hline|toprule|midrule|bottomrule|small|footnotesize|noindent)\b','',t)
    t=re.sub(r'\\[A-Za-z]+\{\}','12',t)      # number macros
    t=re.sub(r'\\[A-Za-z]+\*?(\[[^\]]*\])?\{([^{}]*)\}',r'\2',t)
    t=re.sub(r'\\[A-Za-z]+','12',t)
    t=t.replace('{','').replace('}','')
    return re.sub(r'[ \t]+',' ',t).strip()
tool=l.LanguageTool('en-GB'); tool.picky=True
skip={'WHITESPACE_RULE','EN_QUOTES','MORFOLOGIK_RULE_EN_GB','COMMA_PARENTHESIS_WHITESPACE','UPPERCASE_SENTENCE_START','DASH_RULE','ENGLISH_WORD_REPEAT_BEGINNING_RULE','EN_UNPAIRED_BRACKETS','EN_UNPAIRED_QUOTES','DOUBLE_PUNCTUATION','UNLIKELY_OPENING_PUNCTUATION','SENTENCE_WHITESPACE'}
out=[];cnt=collections.Counter()
for f in sys.argv[1:]:
    intab=False
    for i,line in enumerate(open(f,encoding='utf8'),1):
        if re.search(r'\\begin\{(tabular|table|figure|equation|align)',line): intab=True
        if re.search(r'\\end\{(tabular|table|figure|equation|align)',line): intab=False; continue
        if intab and '\\caption' not in line: continue
        if '&' in line and '\\\\' in line: continue
        t=detex(line)
        if len(t)<40: continue
        for m in tool.check(t):
            if m.rule_id in skip: continue
            cnt[m.rule_id]+=1
            out.append(dict(file=f.split('/')[-1],line=i,rule=m.rule_id,msg=m.message,ctx=t[max(0,m.offset-45):m.offset+m.error_length+35],bad=t[m.offset:m.offset+m.error_length],sug=m.replacements[:3]))
json.dump(out,open('/tmp/lt.json','w'),indent=1)
print(len(out)); print(cnt.most_common(40))
