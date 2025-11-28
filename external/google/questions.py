import requests

sheet_id = "1PpoaEf8LRDR1rR1Txz9XnT9FDb_C7rpISNlZm9b4Bpk"


def get_questions_from_google():
    pathtoCsv = r"https://docs.google.com/spreadsheets/d/{}/export?format=csv".format(
        sheet_id
    )
    t = requests.get(pathtoCsv).text
    row_data = t.split("\r\n")[1:]
    data = []
    for d in row_data:
        ind, question, answer = d.split(",")
        if len(question) > 1 and len(answer) > 1:
            data += [(question, answer)]
    return data
