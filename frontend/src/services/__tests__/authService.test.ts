jest.mock('axios', () => ({
    __esModule: true,
    default: {
        post: jest.fn(),
    },
}));

import axios from 'axios';
import { authService } from '../authService';

const mockedAxios = axios as jest.Mocked<typeof axios>;

describe('authService', () => {
    beforeEach(() => {
        localStorage.clear();
        jest.clearAllMocks();
    });

    describe('login', () => {
        it('should login successfully and store token', async () => {
            const mockTokenResponse = {
                access_token: 'test-token-123',
                token_type: 'bearer',
            };

            mockedAxios.post.mockResolvedValueOnce({
                data: mockTokenResponse,
            });

            const credentials = { username: 'admin', password: 'admin' };
            const result = await authService.login(credentials);

            expect(mockedAxios.post).toHaveBeenCalledWith(
                expect.stringContaining('/api/auth/login-json'),
                credentials
            );
            expect(result).toEqual(mockTokenResponse);
            expect(localStorage.getItem('auth_token')).toBe('test-token-123');
        });

        it('should throw error on failed login', async () => {
            const error = new Error('Invalid credentials');
            mockedAxios.post.mockRejectedValueOnce(error);

            await expect(
                authService.login({ username: 'wrong', password: 'wrong' })
            ).rejects.toThrow('Invalid credentials');
            expect(localStorage.getItem('auth_token')).toBeNull();
        });
    });

    describe('getToken', () => {
        it('should return token from localStorage', () => {
            localStorage.setItem('auth_token', 'test-token');
            expect(authService.getToken()).toBe('test-token');
        });

        it('should return null when no token exists', () => {
            expect(authService.getToken()).toBeNull();
        });
    });

    describe('isAuthenticated', () => {
        it('should return true when token exists', () => {
            localStorage.setItem('auth_token', 'test-token');
            expect(authService.isAuthenticated()).toBe(true);
        });

        it('should return false when no token exists', () => {
            expect(authService.isAuthenticated()).toBe(false);
        });
    });

    describe('logout', () => {
        it('should remove token from localStorage', () => {
            localStorage.setItem('auth_token', 'test-token');
            authService.logout();
            expect(localStorage.getItem('auth_token')).toBeNull();
        });

        it('should not throw error when no token exists', () => {
            expect(() => authService.logout()).not.toThrow();
        });
    });
});

