import React from 'react';
import { render, screen, fireEvent, waitFor, act } from '@testing-library/react';
import '@testing-library/jest-dom';
import Login from '../Login';
import { authService } from '../../services/authService';

jest.mock('../../services/authService');

const mockedAuthService = authService as jest.Mocked<typeof authService>;

describe('Login Component', () => {
    const mockOnLoginSuccess = jest.fn();

    beforeEach(() => {
        jest.clearAllMocks();
    });

    it('should render login form', () => {
        render(<Login onLoginSuccess={mockOnLoginSuccess} />);

        expect(screen.getByRole('heading', { name: 'Iniciar Sesión' })).toBeInTheDocument();
        expect(screen.getByLabelText(/Usuario:/i)).toBeInTheDocument();
        expect(screen.getByLabelText(/Contraseña:/i)).toBeInTheDocument();
        expect(screen.getByRole('button', { name: /Iniciar Sesión/i })).toBeInTheDocument();
    });

    it('should update username and password fields', () => {
        render(<Login onLoginSuccess={mockOnLoginSuccess} />);

        const usernameInput = screen.getByLabelText(/Usuario:/i) as HTMLInputElement;
        const passwordInput = screen.getByLabelText(/Contraseña:/i) as HTMLInputElement;

        fireEvent.change(usernameInput, { target: { value: 'testuser' } });
        fireEvent.change(passwordInput, { target: { value: 'testpass' } });

        expect(usernameInput.value).toBe('testuser');
        expect(passwordInput.value).toBe('testpass');
    });

    it('should call onLoginSuccess on successful login', async () => {
        mockedAuthService.login.mockResolvedValueOnce({
            access_token: 'test-token',
            token_type: 'bearer',
        });

        render(<Login onLoginSuccess={mockOnLoginSuccess} />);

        const usernameInput = screen.getByLabelText(/Usuario:/i);
        const passwordInput = screen.getByLabelText(/Contraseña:/i);
        const submitButton = screen.getByRole('button', { name: /Iniciar Sesión/i });

        fireEvent.change(usernameInput, { target: { value: 'admin' } });
        fireEvent.change(passwordInput, { target: { value: 'admin' } });

        fireEvent.click(submitButton);

        await waitFor(() => {
            expect(mockedAuthService.login).toHaveBeenCalledWith({
                username: 'admin',
                password: 'admin',
            });
            expect(mockOnLoginSuccess).toHaveBeenCalled();
            expect(submitButton).not.toBeDisabled();
        }, { timeout: 3000 });
    });

    it('should display error message on failed login', async () => {
        const error = {
            response: {
                data: {
                    detail: 'Invalid credentials',
                },
            },
        };

        mockedAuthService.login.mockRejectedValueOnce(error);

        render(<Login onLoginSuccess={mockOnLoginSuccess} />);

        const usernameInput = screen.getByLabelText(/Usuario:/i);
        const passwordInput = screen.getByLabelText(/Contraseña:/i);
        const submitButton = screen.getByRole('button', { name: /Iniciar Sesión/i });

        fireEvent.change(usernameInput, { target: { value: 'wrong' } });
        fireEvent.change(passwordInput, { target: { value: 'wrong' } });

        fireEvent.click(submitButton);

        await waitFor(() => {
            expect(screen.getByText('Invalid credentials')).toBeInTheDocument();
            expect(submitButton).not.toBeDisabled();
        }, { timeout: 3000 });

        expect(mockOnLoginSuccess).not.toHaveBeenCalled();
    });


    it('should disable form fields while loading', async () => {
        let resolveLogin: (value: any) => void;
        const loginPromise = new Promise<any>((resolve) => {
            resolveLogin = resolve;
        });

        mockedAuthService.login.mockImplementation(() => loginPromise);

        render(<Login onLoginSuccess={mockOnLoginSuccess} />);

        const usernameInput = screen.getByLabelText(/Usuario:/i);
        const passwordInput = screen.getByLabelText(/Contraseña:/i);
        const submitButton = screen.getByRole('button', { name: /Iniciar Sesión/i });

        fireEvent.change(usernameInput, { target: { value: 'admin' } });
        fireEvent.change(passwordInput, { target: { value: 'admin' } });
        fireEvent.click(submitButton);

        await waitFor(() => {
            expect(submitButton).toBeDisabled();
            expect(usernameInput).toBeDisabled();
            expect(passwordInput).toBeDisabled();
            expect(screen.getByText(/Iniciando sesión.../i)).toBeInTheDocument();
        });

        await act(async () => {
            resolveLogin!({ access_token: 'test-token', token_type: 'bearer' });
            await loginPromise;
        });

        await waitFor(() => {
            expect(submitButton).not.toBeDisabled();
        }, { timeout: 1000 });
    });

    it('should prevent form submission with empty fields', () => {
        render(<Login onLoginSuccess={mockOnLoginSuccess} />);

        const submitButton = screen.getByRole('button', { name: /Iniciar Sesión/i });
        const form = submitButton.closest('form');

        if (form) {
            fireEvent.submit(form);
        }
    });
});

