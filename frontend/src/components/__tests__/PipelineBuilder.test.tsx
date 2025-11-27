import React from 'react';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import '@testing-library/jest-dom';
import PipelineBuilder from '../PipelineBuilder';
import { pipelinesApi } from '../../services/api';

jest.mock('../../services/api');

const mockedPipelinesApi = pipelinesApi as jest.Mocked<typeof pipelinesApi>;

describe('PipelineBuilder Component', () => {
    beforeEach(() => {
        jest.clearAllMocks();
        jest.spyOn(console, 'error').mockImplementation(() => { });
        window.alert = jest.fn();
        window.confirm = jest.fn(() => true);
    });

    afterEach(() => {
        jest.restoreAllMocks();
    });

    it('should render pipeline builder', async () => {
        mockedPipelinesApi.getAll.mockResolvedValueOnce([]);

        render(<PipelineBuilder />);

        expect(screen.getByText('Pipeline Builder')).toBeInTheDocument();
        expect(screen.getByText('New Pipeline')).toBeInTheDocument();
    });

    it('should load pipelines on mount', async () => {
        const mockPipelines = [
            {
                id: 1,
                name: 'Test Pipeline',
                steps: [],
                terminal_rules: [],
                created_at: '2024-01-01T00:00:00',
            },
        ];

        mockedPipelinesApi.getAll.mockResolvedValueOnce(mockPipelines);

        render(<PipelineBuilder />);

        await waitFor(() => {
            expect(mockedPipelinesApi.getAll).toHaveBeenCalled();
        });
    });

    it('should create new pipeline when clicking New Pipeline button', () => {
        mockedPipelinesApi.getAll.mockResolvedValueOnce([]);

        render(<PipelineBuilder />);

        const newPipelineButton = screen.getByText('New Pipeline');
        fireEvent.click(newPipelineButton);

        const nameInput = screen.getByPlaceholderText('Enter pipeline name') as HTMLInputElement;
        expect(nameInput.value).toBe('');
    });

    it('should update pipeline name', () => {
        mockedPipelinesApi.getAll.mockResolvedValueOnce([]);

        render(<PipelineBuilder />);

        const nameInput = screen.getByPlaceholderText('Enter pipeline name') as HTMLInputElement;
        fireEvent.change(nameInput, { target: { value: 'My Pipeline' } });

        expect(nameInput.value).toBe('My Pipeline');
    });

    it('should add a step', () => {
        mockedPipelinesApi.getAll.mockResolvedValueOnce([]);

        render(<PipelineBuilder />);

        const addStepButton = screen.getByText('+ Add Step');
        fireEvent.click(addStepButton);

        expect(screen.getByText(/Step 1:/i)).toBeInTheDocument();
    });

    it('should remove a step', () => {
        mockedPipelinesApi.getAll.mockResolvedValueOnce([]);

        render(<PipelineBuilder />);

        const addStepButton = screen.getByText('+ Add Step');
        fireEvent.click(addStepButton);

        const removeButton = screen.getByText('Remove');
        fireEvent.click(removeButton);

        expect(screen.queryByText(/Step 1:/i)).not.toBeInTheDocument();
    });

    it('should add a terminal rule', () => {
        mockedPipelinesApi.getAll.mockResolvedValueOnce([]);

        render(<PipelineBuilder />);

        const addRuleButton = screen.getByText('+ Add Rule');
        fireEvent.click(addRuleButton);

        expect(screen.getByText(/Rule 1/i)).toBeInTheDocument();
    });

    it('should remove a terminal rule', () => {
        mockedPipelinesApi.getAll.mockResolvedValueOnce([]);

        render(<PipelineBuilder />);

        const addRuleButton = screen.getByText('+ Add Rule');
        fireEvent.click(addRuleButton);

        const removeButtons = screen.getAllByText('Remove');
        fireEvent.click(removeButtons[removeButtons.length - 1]);

        expect(screen.queryByText(/Rule 1/i)).not.toBeInTheDocument();
    });

    it('should create a new pipeline', async () => {
        mockedPipelinesApi.getAll.mockResolvedValueOnce([]);
        const newPipeline = {
            id: 1,
            name: 'New Pipeline',
            steps: [],
            terminal_rules: [],
            created_at: '2024-01-01T00:00:00',
        };
        mockedPipelinesApi.create.mockResolvedValueOnce(newPipeline);
        mockedPipelinesApi.getAll.mockResolvedValueOnce([newPipeline]);

        render(<PipelineBuilder />);

        const nameInput = screen.getByPlaceholderText('Enter pipeline name');
        fireEvent.change(nameInput, { target: { value: 'New Pipeline' } });

        const createButton = screen.getByText('Create Pipeline');
        fireEvent.click(createButton);

        await waitFor(() => {
            expect(mockedPipelinesApi.create).toHaveBeenCalledWith(
                expect.objectContaining({
                    name: 'New Pipeline',
                })
            );
        });
    });

    it('should select and load existing pipeline', async () => {
        const mockPipelines = [
            {
                id: 1,
                name: 'Test Pipeline',
                steps: [{ step_type: 'dti_rule', params: {} }],
                terminal_rules: [{ condition: 'true', status: 'APPROVED' }],
                created_at: '2024-01-01T00:00:00',
            },
        ];

        mockedPipelinesApi.getAll.mockResolvedValueOnce(mockPipelines);
        mockedPipelinesApi.getById.mockResolvedValueOnce(mockPipelines[0]);

        render(<PipelineBuilder />);

        await waitFor(() => {
            expect(screen.getByText('Test Pipeline')).toBeInTheDocument();
        });

        const select = screen.getByDisplayValue('Select existing pipeline...');
        fireEvent.change(select, { target: { value: '1' } });

        await waitFor(() => {
            expect(mockedPipelinesApi.getById).toHaveBeenCalledWith(1);
        });
    });

    it('should update existing pipeline', async () => {
        const mockPipeline = {
            id: 1,
            name: 'Test Pipeline',
            steps: [],
            terminal_rules: [],
            created_at: '2024-01-01T00:00:00',
        };

        mockedPipelinesApi.getAll.mockResolvedValueOnce([mockPipeline]);
        mockedPipelinesApi.getById.mockResolvedValueOnce(mockPipeline);
        mockedPipelinesApi.update.mockResolvedValueOnce({
            ...mockPipeline,
            name: 'Updated Pipeline',
        });
        mockedPipelinesApi.getAll.mockResolvedValueOnce([
            { ...mockPipeline, name: 'Updated Pipeline' },
        ]);

        render(<PipelineBuilder />);

        await waitFor(() => {
            const select = screen.getByDisplayValue('Select existing pipeline...') as HTMLSelectElement;
            expect(select).toBeInTheDocument();
        });

        const select = screen.getByDisplayValue('Select existing pipeline...') as HTMLSelectElement;
        fireEvent.change(select, { target: { value: '1' } });

        await waitFor(() => {
            expect(mockedPipelinesApi.getById).toHaveBeenCalledWith(1);
        }, { timeout: 3000 });

        await waitFor(() => {
            const nameInput = screen.getByPlaceholderText('Enter pipeline name') as HTMLInputElement;
            expect(nameInput.value).toBe('Test Pipeline');
        }, { timeout: 5000 });

        const nameInput = screen.getByPlaceholderText('Enter pipeline name') as HTMLInputElement;
        fireEvent.change(nameInput, { target: { value: 'Updated Pipeline' } });

        await waitFor(() => {
            const updateButton = screen.getByRole('button', { name: /Update Pipeline/i });
            fireEvent.click(updateButton);
        });

        await waitFor(() => {
            expect(mockedPipelinesApi.update).toHaveBeenCalled();
        });
    });

    it('should delete pipeline', async () => {
        const mockPipeline = {
            id: 1,
            name: 'Test Pipeline',
            steps: [],
            terminal_rules: [],
            created_at: '2024-01-01T00:00:00',
        };

        mockedPipelinesApi.getAll.mockResolvedValueOnce([mockPipeline]);
        mockedPipelinesApi.getById.mockResolvedValueOnce(mockPipeline);
        mockedPipelinesApi.delete.mockResolvedValueOnce(undefined);
        mockedPipelinesApi.getAll.mockResolvedValueOnce([]);

        render(<PipelineBuilder />);

        await waitFor(() => {
            const select = screen.getByDisplayValue('Select existing pipeline...') as HTMLSelectElement;
            expect(select).toBeInTheDocument();
        });

        const select = screen.getByDisplayValue('Select existing pipeline...') as HTMLSelectElement;
        fireEvent.change(select, { target: { value: '1' } });

        await waitFor(() => {
            expect(mockedPipelinesApi.getById).toHaveBeenCalledWith(1);
        }, { timeout: 3000 });

        await waitFor(() => {
            const nameInput = screen.getByPlaceholderText('Enter pipeline name') as HTMLInputElement;
            expect(nameInput.value).toBe('Test Pipeline');
        }, { timeout: 5000 });

        await waitFor(() => {
            const deleteButton = screen.getByRole('button', { name: /Delete Pipeline/i });
            expect(deleteButton).toBeInTheDocument();
            fireEvent.click(deleteButton);
        });

        await waitFor(() => {
            expect(mockedPipelinesApi.delete).toHaveBeenCalledWith(1);
        });
    });
});

