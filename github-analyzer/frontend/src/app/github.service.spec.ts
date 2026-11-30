import { describe, it, expect, beforeEach, afterEach } from 'vitest';
import { TestBed } from '@angular/core/testing';
import { provideHttpClient } from '@angular/common/http';
import { HttpTestingController, provideHttpClientTesting } from '@angular/common/http/testing';
import { GithubService, GithubUserResponse } from './github.service';

describe('GithubService', () => {
    let service: GithubService;
    let httpMock: HttpTestingController;

    beforeEach(() => {
        TestBed.configureTestingModule({
            providers: [
                GithubService,
                provideHttpClient(),
                provideHttpClientTesting(),
            ],
        });
        service = TestBed.inject(GithubService);
        httpMock = TestBed.inject(HttpTestingController);
    });

    afterEach(() => {
        httpMock.verify();
    });

    it('should be created', () => {
        expect(service).toBeTruthy();
    });

    it('should fetch user data from the correct URL with query params', () => {
        const mockResponse: GithubUserResponse = {
            username: 'octocat',
            name: 'The Octocat',
            avatar_url: null,
            profile_url: null,
            followers: 42,
            repos: [],
            repo_count: 0,
            most_used_language: null,
            languages: [],
        };

        service.getUser('octocat').subscribe((data) => {
            expect(data).toEqual(mockResponse);
        });

        const req = httpMock.expectOne('http://127.0.0.1:8000/api/user?username=octocat');
        expect(req.request.method).toBe('GET');
        req.flush(mockResponse);
    });
});
