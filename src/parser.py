from PySide6.QtWidgets import QMessageBox
from bs4 import BeautifulSoup
import requests, re, datetime, calendar
from PySide6.QtCore import QByteArray

class Parser:
    def __init__(self):
        #параметр g определяет номер группы!
        self.url = "https://www.kstu.ru/www_GFgrid.jsp?k=0&t=0&l=0&v=0&f=320"
        self.headers_nah = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) '
                          'Chrome/90.0.4430.85 Safari/537.36'
        }
        self.response = requests.get(self.url, headers=self.headers_nah).text
        self.soup = BeautifulSoup(self.response, 'html.parser')

    def get_groups(self, course, flag=True):
        names = []
        g_ids = []

        for div in self.soup.find_all('div', class_='col-2 my_hashtag'):
            group_name = div.get_text(strip=True)
            html_code = str(div)
            if course == 1 or course == None:
                match = re.search(r"851-\d{2}", html_code)
            elif course == 2:
                match = re.search(r"841-\d{2}", html_code)
            elif course == 3:
                match = re.search(r"\d{1}31-(\d{3}|\d{2})", html_code)
            elif course == 4:
                match = re.search(r"\d{4}-\d{2}", html_code)

            if match:
                value_g = re.findall(r'\d{5}', html_code)[0]
                names.append(group_name)
                g_ids.append(value_g)
        if flag:
            return names, g_ids  # возвращаем оба списка
        return g_ids


    def get_schedule(self, index, course, date, parent=None):
        g = self.get_groups(course, flag=False)[index]
        url_schedule = f"https://www.kstu.ru/www_Ggrid.jsp?f=320&d={date[0]}&g={g}"

        response_text = requests.get(url_schedule, headers=self.headers_nah).text
        soup = BeautifulSoup(response_text, 'html.parser')

        table = soup.find('div', class_="col-12 d-none d-md-block mygrid")
        if not table:
            QMessageBox.information(parent, "Ошибка", "Таблица расписания не найдена")
            return
        rows = table.find_all('tr')[1:]

        i = 0
        result = []
        for row in rows:
            tds = row.find_all('td')
            for td in tds:
                letters = []
                div = td.find_all('div', attrs={'style': " max-width:180; overflow-wrap: anywhere;"})
                if div:
                    div = div[0]

                    cab_b = div.find('b')
                    cab = cab_b.get_text(strip=True) if cab_b else None

                    label = str(div.find('br')).split("br")[1][1:-1]
                    label = label if '' != label else None

                    teacher_a = div.find('a')
                    teacher = teacher_a.get_text(strip=True) if teacher_a else None

                    data = f'{i + 1} пара: {cab} {label} {teacher}'

                    if cab is None or label is None or teacher is None:
                        data = f'{i + 1} пара: -'
                    letters.append(data)
                result.append(letters)

            i += 1
        result = [letter for letter in result if letter][date[1]::6]
        text = ''
        for el in result:
            text += (el[0] + '\n')
        QMessageBox.information(parent, "Расписание", text)