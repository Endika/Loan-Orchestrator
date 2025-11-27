import React from 'react';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import '@testing-library/jest-dom';
import RunPanel from '../RunPanel';
import { applicationsApi, pipelinesApi, runsApi } from '../../services/api';

jest.mock('../../services/api');

const mockedApplicationsApi = applicationsApi as jest.Mocked<typeof applicationsApi>;
const mockedPipelinesApi = pipelinesApi as jest.Mocked<typeof pipelinesApi>;
const mockedRunsApi = runsApi as jest.Mocked<typeof runsApi>;

describe('RunPanel Component', () => {
    beforeEach(() => {
        jest.clearAllMocks();
        jest.spyOn(console, 'error').mockImplementation(() => { });
        window.alert = jest.fn();
    });

    afterEach(() => {
        jest.restoreAllMocks();
    });

    it('should render run panel', async () => {
        mockedApplicationsApi.getAll.mockResolvedValueOnce([]);
        mockedPipelinesApi.getAll.mockResolvedValueOnce([]);
        mockedRunsApi.getAll.mockResolvedValueOnce([]);

        render(<RunPanel />);

        expect(screen.getByText('Run Panel')).toBeInTheDocument();
    });

    it('should load data on mount', async () => {
        mockedApplicationsApi.getAll.mockResolvedValueOnce([]);
        mockedPipelinesApi.getAll.mockResolvedValueOnce([]);
        mockedRunsApi.getAll.mockResolvedValueOnce([]);

        render(<RunPanel />);

        await waitFor(() => {
            expect(mockedApplicationsApi.getAll).toHaveBeenCalled();
            expect(mockedPipelinesApi.getAll).toHaveBeenCalled();
            expect(mockedRunsApi.getAll).toHaveBeenCalled();
        });
    });

    it('should show create application form', () => {
        mockedApplicationsApi.getAll.mockResolvedValueOnce([]);
        mockedPipelinesApi.getAll.mockResolvedValueOnce([]);
        mockedRunsApi.getAll.mockResolvedValueOnce([]);

        render(<RunPanel />);

        const createButton = screen.getByText('+ Create New Application');
        fireEvent.click(createButton);

        expect(screen.getByText(/Applicant Name \*/i)).toBeInTheDocument();
        expect(screen.getByText(/Loan Purpose \*/i)).toBeInTheDocument();
    });

    it('should create a new application', async () => {
        const newApplication = {
            applicant_name: 'John Doe',
            amount: 10000,
            monthly_income: 3000,
            declared_debts: 500,
            country: 'ES',
            loan_purpose: 'Home improvement',
        };

        const createdApplication = {
            ...newApplication,
            id: 1,
            created_at: '2024-01-01T00:00:00',
        };

        mockedApplicationsApi.getAll.mockResolvedValueOnce([]);
        mockedPipelinesApi.getAll.mockResolvedValueOnce([]);
        mockedRunsApi.getAll.mockResolvedValueOnce([]);
        mockedApplicationsApi.create.mockResolvedValueOnce(createdApplication);
        mockedApplicationsApi.getAll.mockResolvedValueOnce([createdApplication]);
        mockedPipelinesApi.getAll.mockResolvedValueOnce([]);
        mockedRunsApi.getAll.mockResolvedValueOnce([]);

        render(<RunPanel />);

        const createButton = screen.getByText('+ Create New Application');
        fireEvent.click(createButton);

        const formGroup = screen.getByText(/Applicant Name \*/i).closest('.form-group');
        const nameInput = formGroup?.querySelector('input') as HTMLInputElement;
        const purposeFormGroup = screen.getByText(/Loan Purpose \*/i).closest('.form-group');
        const purposeInput = purposeFormGroup?.querySelector('textarea') as HTMLTextAreaElement;
        const amountFormGroup = screen.getByText(/Amount/i).closest('.form-group');
        const amountInput = amountFormGroup?.querySelector('input') as HTMLInputElement;

        fireEvent.change(nameInput, { target: { value: 'John Doe' } });
        fireEvent.change(purposeInput, { target: { value: 'Home improvement' } });
        fireEvent.change(amountInput, { target: { value: '10000' } });

        const submitButtons = screen.getAllByText('Create Application');
        const submitButton = submitButtons.find(btn => btn.tagName === 'BUTTON') as HTMLButtonElement;
        fireEvent.click(submitButton);

        await waitFor(() => {
            expect(mockedApplicationsApi.create).toHaveBeenCalledWith(
                expect.objectContaining({
                    applicant_name: 'John Doe',
                    loan_purpose: 'Home improvement',
                })
            );
        });
    });

    it('should not create application without required fields', async () => {
        mockedApplicationsApi.getAll.mockResolvedValueOnce([]);
        mockedPipelinesApi.getAll.mockResolvedValueOnce([]);
        mockedRunsApi.getAll.mockResolvedValueOnce([]);

        render(<RunPanel />);

        const createButton = screen.getByText('+ Create New Application');
        fireEvent.click(createButton);

        const submitButtons = screen.getAllByText('Create Application');
        const submitButton = submitButtons.find(btn => btn.tagName === 'BUTTON') || submitButtons[0];
        fireEvent.click(submitButton);

        expect(window.alert).toHaveBeenCalledWith('Please fill in all required fields');
        expect(mockedApplicationsApi.create).not.toHaveBeenCalled();
    });

    it('should run pipeline with selected application and pipeline', async () => {
        const mockApplication = {
            id: 1,
            applicant_name: 'John Doe',
            amount: 10000,
            monthly_income: 3000,
            declared_debts: 500,
            country: 'ES',
            loan_purpose: 'Home improvement',
            created_at: '2024-01-01T00:00:00',
        };

        const mockPipeline = {
            id: 1,
            name: 'Test Pipeline',
            steps: [],
            terminal_rules: [],
            created_at: '2024-01-01T00:00:00',
        };

        const mockRun = {
            id: 1,
            application_id: 1,
            pipeline_id: 1,
            status: 'APPROVED',
            logs: [],
            created_at: '2024-01-01T00:00:00',
        };

        mockedApplicationsApi.getAll.mockResolvedValueOnce([mockApplication]);
        mockedPipelinesApi.getAll.mockResolvedValueOnce([mockPipeline]);
        mockedRunsApi.getAll.mockResolvedValueOnce([]);
        mockedRunsApi.create.mockResolvedValueOnce(mockRun);
        mockedApplicationsApi.getAll.mockResolvedValueOnce([mockApplication]);
        mockedPipelinesApi.getAll.mockResolvedValueOnce([mockPipeline]);
        mockedRunsApi.getAll.mockResolvedValueOnce([mockRun]);

        render(<RunPanel />);

        await waitFor(() => {
            expect(screen.getByText('Run Panel')).toBeInTheDocument();
        });

        const applicationLabel = screen.getByText(/Select Application/i);
        const applicationSelect = applicationLabel.closest('.form-group')?.querySelector('select') as HTMLSelectElement;
        expect(applicationSelect).toBeInTheDocument();
        fireEvent.change(applicationSelect, { target: { value: '1' } });

        await waitFor(() => {
            const pipelineLabel = screen.getByText(/Select Pipeline/i);
            const pipelineSelect = pipelineLabel.closest('.form-group')?.querySelector('select') as HTMLSelectElement;
            expect(pipelineSelect).toBeInTheDocument();
            fireEvent.change(pipelineSelect, { target: { value: '1' } });
        });

        const runButtons = screen.getAllByText('Run Pipeline');
        const runButton = runButtons.find(btn => btn.tagName === 'BUTTON') || runButtons[0];
        fireEvent.click(runButton);

        await waitFor(() => {
            expect(mockedRunsApi.create).toHaveBeenCalledWith({
                application_id: 1,
                pipeline_id: 1,
            });
        });
    });

    it('should not run pipeline without selection', async () => {
        mockedApplicationsApi.getAll.mockResolvedValueOnce([]);
        mockedPipelinesApi.getAll.mockResolvedValueOnce([]);
        mockedRunsApi.getAll.mockResolvedValueOnce([]);

        render(<RunPanel />);

        const runButtons = screen.getAllByText('Run Pipeline');
        const runButton = runButtons.find(btn => btn.tagName === 'BUTTON') || runButtons[0];
        fireEvent.click(runButton);

        expect(window.alert).toHaveBeenCalledWith('Please select both an application and a pipeline');
        expect(mockedRunsApi.create).not.toHaveBeenCalled();
    });

    it('should display run history', async () => {
        const mockRun = {
            id: 1,
            application_id: 1,
            pipeline_id: 1,
            status: 'APPROVED',
            logs: [],
            created_at: '2024-01-01T00:00:00',
        };

        const mockApplication = {
            id: 1,
            applicant_name: 'John Doe',
            amount: 10000,
            monthly_income: 3000,
            declared_debts: 500,
            country: 'ES',
            loan_purpose: 'Home improvement',
            created_at: '2024-01-01T00:00:00',
        };

        const mockPipeline = {
            id: 1,
            name: 'Test Pipeline',
            steps: [],
            terminal_rules: [],
            created_at: '2024-01-01T00:00:00',
        };

        mockedApplicationsApi.getAll.mockResolvedValueOnce([mockApplication]);
        mockedPipelinesApi.getAll.mockResolvedValueOnce([mockPipeline]);
        mockedRunsApi.getAll.mockResolvedValueOnce([mockRun]);

        render(<RunPanel />);

        await waitFor(() => {
            expect(screen.getByText(/Run #1/i)).toBeInTheDocument();
        });
    });

    it('should display empty state when no runs exist', async () => {
        mockedApplicationsApi.getAll.mockResolvedValueOnce([]);
        mockedPipelinesApi.getAll.mockResolvedValueOnce([]);
        mockedRunsApi.getAll.mockResolvedValueOnce([]);

        render(<RunPanel />);

        await waitFor(() => {
            expect(
                screen.getByText(/No runs yet. Create and run a pipeline to see results./i)
            ).toBeInTheDocument();
        });
    });

    it('should select and display run details', async () => {
        const mockRun = {
            id: 1,
            application_id: 1,
            pipeline_id: 1,
            status: 'APPROVED',
            logs: [
                {
                    step_type: 'dti_rule',
                    status: 'passed',
                    output: { dti: 0.3 },
                    message: 'DTI check passed',
                },
            ],
            created_at: '2024-01-01T00:00:00',
        };

        const mockApplication = {
            id: 1,
            applicant_name: 'John Doe',
            amount: 10000,
            monthly_income: 3000,
            declared_debts: 500,
            country: 'ES',
            loan_purpose: 'Home improvement',
            created_at: '2024-01-01T00:00:00',
        };

        const mockPipeline = {
            id: 1,
            name: 'Test Pipeline',
            steps: [],
            terminal_rules: [],
            created_at: '2024-01-01T00:00:00',
        };

        mockedApplicationsApi.getAll.mockResolvedValueOnce([mockApplication]);
        mockedPipelinesApi.getAll.mockResolvedValueOnce([mockPipeline]);
        mockedRunsApi.getAll.mockResolvedValueOnce([mockRun]);
        mockedRunsApi.getById.mockResolvedValueOnce(mockRun);

        render(<RunPanel />);

        await waitFor(() => {
            const runElement = screen.getByText(/Run #1/i);
            fireEvent.click(runElement.closest('div')!);
        });

        await waitFor(() => {
            expect(screen.getByText(/Run Details #1/i)).toBeInTheDocument();
            expect(screen.getByText(/dti_rule/i)).toBeInTheDocument();
        });
    });

    it('should cancel create application form', () => {
        mockedApplicationsApi.getAll.mockResolvedValueOnce([]);
        mockedPipelinesApi.getAll.mockResolvedValueOnce([]);
        mockedRunsApi.getAll.mockResolvedValueOnce([]);

        render(<RunPanel />);

        const createButton = screen.getByText('+ Create New Application');
        fireEvent.click(createButton);

        const cancelButton = screen.getByText('Cancel');
        fireEvent.click(cancelButton);

        expect(screen.queryByText(/Applicant Name \*/i)).not.toBeInTheDocument();
    });
});

