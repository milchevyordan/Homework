Обяснение на github.service.ts

Файлът github.service.ts е специализиран Angular сервиз, чиято единствена задача е да комуникира с бекенда (да прави HTTP заявки) и да извлича данни за потребителите от GitHub.

Ето детайлно обяснение на всяка част от него:

1. TypeScript интерфейси (Repo, Language, GithubUserResponse)
Тези интерфейси описват как точно изглеждат данните (структурата на JSON отговора), които получаваме от бекенда:
- Repo: Съдържа име на репозиторий, език, URL адрес, описание, брой звезди и дали е fork.
- Language: Съдържа име на език и брой пъти, в които е използван.
- GithubUserResponse: Главният обект с данни за потребителя (потребителско име, брой последователи, списък с репозиторита, най-използван език и т.н.).

2. Декоратор @Injectable
@Injectable({
    providedIn: 'root'
})
Този декоратор казва на Angular, че този клас е услуга (service). Параметърът providedIn: 'root' означава, че сервизът е глобален (singleton) и може да бъде инжектиран навсякъде в приложението, без да се налага да се регистрира ръчно в модули.

3. Конструктор и HTTP клиент
constructor(private http: HttpClient) {}
Тук Angular автоматично инжектира HttpClient – вградения инструмент в Angular за изпращане на HTTP заявки (GET, POST и т.н.).

4. Методът getUser(username: string)
getUser(username: string): Observable<GithubUserResponse> {
    const params = new HttpParams().set('username', username);
    return this.http.get<GithubUserResponse>(this.apiUrl, { params });
}
Този метод приема потребителско име, създава HTTP заявка с параметри (?username=...) и изпраща GET заявка към бекенда на адрес http://127.0.0.1:8000/api/user. Методът връща RxJS Observable, който компонентът слуша, за да получи данните асинхронно.
