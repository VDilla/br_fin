import re

def parse_rubric(pages):
    criteria=[]
    pattern=re.compile(r"([^\\n:]{3,100})\\s*[:\\-–]\\s*(\\d+(?:\\.\\d+)?\\s*(?:%|marks?|points?))", re.I)
    for page in pages:
        for line in page.get("text", "").splitlines():
            match=pattern.search(line.strip())
            if match:
                criteria.append({"criterion":match.group(1).strip(),"marks":match.group(2).strip(),
                    "plain_words":"What the marker expects you to demonstrate","page":page.get("page",1)})
    return criteria
