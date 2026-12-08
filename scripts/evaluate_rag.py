from ai.rag.answer import answer_question

def main():
    pages = [{"file":"sample.txt","page":1,"text":"The word limit is 1200 words."}]
    print(answer_question("What is the word limit?", pages))

if __name__ == "__main__":
    main()
