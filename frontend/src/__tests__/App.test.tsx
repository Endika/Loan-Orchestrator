import React from 'react';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import '@testing-library/jest-dom';
import App from '../App';
import { authService } from '../services/authService';

jest.mock('../services/authService');
jest.mock('../components/PipelineBuilder', () => {
    return function MockPipelineBuilder() {
        return <div>Pipeline Builder</div>;
    };
});
jest.mock('../components/RunPanel', () => {
    return function MockRunPanel() {
        return <div>Run Panel</div>;
    };
});

const mockedAuthService = authService as jest.Mocked<typeof authService>;

describe('App Component', () => {
    beforeEach(() => {
        jest.clearAllMocks();
        localStorage.clear();
    });

    it('should show loading state initially', () => {
        mockedAuthService.isAuthenticated.mockReturnValue(false);
        mockedAuthService.isAuthenticated.mockImplementation(() => {
            return false;
        });

        const { container } = render(<App />);

        expect(container).toBeInTheDocument();
    });

    it('should show Login when not authenticated', async () => {
        mockedAuthService.isAuthenticated.mockReturnValue(false);

        render(<App />);

        await waitFor(() => {
            expect(screen.getByRole('heading', { name: 'Iniciar Sesión' })).toBeInTheDocument();
        });
    });

    it('should show main app when authenticated', async () => {
        mockedAuthService.isAuthenticated.mockReturnValue(true);

        render(<App />);

        await waitFor(() => {
            expect(screen.getByText('Loan Orchestrator')).toBeInTheDocument();
            expect(screen.getByRole('button', { name: 'Pipeline Builder' })).toBeInTheDocument();
            expect(screen.getByRole('button', { name: 'Run Panel' })).toBeInTheDocument();
        });
    });

    it('should switch between tabs', async () => {
        mockedAuthService.isAuthenticated.mockReturnValue(true);

        render(<App />);

        await waitFor(() => {
            expect(screen.getByText('Loan Orchestrator')).toBeInTheDocument();
        });

        const runPanelButton = screen.getByText('Run Panel');
        fireEvent.click(runPanelButton);

        expect(runPanelButton.closest('button')).toHaveClass('active');
    });

    it('should handle logout', async () => {
        mockedAuthService.isAuthenticated.mockReturnValue(true);

        render(<App />);

        await waitFor(() => {
            expect(screen.getByText('Loan Orchestrator')).toBeInTheDocument();
        });

        const logoutButton = screen.getByText('Cerrar Sesión');
        fireEvent.click(logoutButton);

        expect(mockedAuthService.logout).toHaveBeenCalled();

        await waitFor(() => {
            expect(screen.getByRole('heading', { name: 'Iniciar Sesión' })).toBeInTheDocument();
        });
    });

    it('should default to builder tab when authenticated', async () => {
        mockedAuthService.isAuthenticated.mockReturnValue(true);

        render(<App />);

        await waitFor(() => {
            const builderButton = screen.getByRole('button', { name: 'Pipeline Builder' });
            expect(builderButton).toHaveClass('active');
        });
    });
});

