jest.mock('axios', () => {
    const mockAxiosInstance = {
        get: jest.fn(),
        post: jest.fn(),
        put: jest.fn(),
        delete: jest.fn(),
        interceptors: {
            request: { use: jest.fn() },
            response: { use: jest.fn() },
        },
    };

    return {
        __esModule: true,
        default: {
            create: jest.fn(() => mockAxiosInstance),
        },
    };
});

jest.mock('../authService', () => ({
    authService: {
        getToken: jest.fn(),
        logout: jest.fn(),
    },
}));

import axios from 'axios';
import { applicationsApi, pipelinesApi, runsApi } from '../api';
import { authService } from '../authService';

const mockedAuthService = authService as jest.Mocked<typeof authService>;

const mockAxiosInstance = (axios.create as jest.Mock)();

describe('API Services', () => {
    beforeEach(() => {
        jest.clearAllMocks();
        mockedAuthService.getToken.mockReturnValue('test-token');
    });

    describe('applicationsApi', () => {
        describe('getAll', () => {
            it('should fetch all applications', async () => {
                const mockApplications = [
                    {
                        id: 1,
                        applicant_name: 'John Doe',
                        amount: 10000,
                        monthly_income: 3000,
                        declared_debts: 500,
                        country: 'ES',
                        loan_purpose: 'Home improvement',
                        created_at: '2024-01-01T00:00:00',
                    },
                ];

                mockAxiosInstance.get.mockResolvedValueOnce({ data: mockApplications });

                const result = await applicationsApi.getAll();

                expect(mockAxiosInstance.get).toHaveBeenCalledWith('/applications');
                expect(result).toEqual(mockApplications);
            });

            it('should handle errors when fetching applications', async () => {
                const error = new Error('Network error');
                mockAxiosInstance.get.mockRejectedValueOnce(error);

                await expect(applicationsApi.getAll()).rejects.toThrow('Network error');
            });
        });

        describe('create', () => {
            it('should create a new application', async () => {
                const newApplication = {
                    applicant_name: 'Jane Doe',
                    amount: 20000,
                    monthly_income: 4000,
                    declared_debts: 1000,
                    country: 'FR',
                    loan_purpose: 'Car purchase',
                };

                const createdApplication = {
                    ...newApplication,
                    id: 2,
                    created_at: '2024-01-02T00:00:00',
                };

                mockAxiosInstance.post.mockResolvedValueOnce({ data: createdApplication });

                const result = await applicationsApi.create(newApplication);

                expect(mockAxiosInstance.post).toHaveBeenCalledWith('/applications', newApplication);
                expect(result).toEqual(createdApplication);
            });
        });
    });

    describe('pipelinesApi', () => {
        describe('getAll', () => {
            it('should fetch all pipelines', async () => {
                const mockPipelines = [
                    {
                        id: 1,
                        name: 'Test Pipeline',
                        steps: [],
                        terminal_rules: [],
                        created_at: '2024-01-01T00:00:00',
                    },
                ];

                mockAxiosInstance.get.mockResolvedValueOnce({ data: mockPipelines });

                const result = await pipelinesApi.getAll();

                expect(mockAxiosInstance.get).toHaveBeenCalledWith('/pipelines');
                expect(result).toEqual(mockPipelines);
            });
        });

        describe('getById', () => {
            it('should fetch a pipeline by id', async () => {
                const mockPipeline = {
                    id: 1,
                    name: 'Test Pipeline',
                    steps: [],
                    terminal_rules: [],
                    created_at: '2024-01-01T00:00:00',
                };

                mockAxiosInstance.get.mockResolvedValueOnce({ data: mockPipeline });

                const result = await pipelinesApi.getById(1);

                expect(mockAxiosInstance.get).toHaveBeenCalledWith('/pipelines/1');
                expect(result).toEqual(mockPipeline);
            });
        });

        describe('create', () => {
            it('should create a new pipeline', async () => {
                const newPipeline = {
                    name: 'New Pipeline',
                    steps: [],
                    terminal_rules: [],
                };

                const createdPipeline = {
                    ...newPipeline,
                    id: 2,
                    created_at: '2024-01-02T00:00:00',
                };

                mockAxiosInstance.post.mockResolvedValueOnce({ data: createdPipeline });

                const result = await pipelinesApi.create(newPipeline);

                expect(mockAxiosInstance.post).toHaveBeenCalledWith('/pipelines', newPipeline);
                expect(result).toEqual(createdPipeline);
            });
        });

        describe('update', () => {
            it('should update an existing pipeline', async () => {
                const updateData = {
                    name: 'Updated Pipeline',
                };

                const updatedPipeline = {
                    id: 1,
                    name: 'Updated Pipeline',
                    steps: [],
                    terminal_rules: [],
                    created_at: '2024-01-01T00:00:00',
                };

                mockAxiosInstance.put.mockResolvedValueOnce({ data: updatedPipeline });

                const result = await pipelinesApi.update(1, updateData);

                expect(mockAxiosInstance.put).toHaveBeenCalledWith('/pipelines/1', updateData);
                expect(result).toEqual(updatedPipeline);
            });
        });

        describe('delete', () => {
            it('should delete a pipeline', async () => {
                mockAxiosInstance.delete.mockResolvedValueOnce({});

                await pipelinesApi.delete(1);

                expect(mockAxiosInstance.delete).toHaveBeenCalledWith('/pipelines/1');
            });
        });
    });

    describe('runsApi', () => {
        describe('getAll', () => {
            it('should fetch all runs', async () => {
                const mockRuns = [
                    {
                        id: 1,
                        application_id: 1,
                        pipeline_id: 1,
                        status: 'APPROVED',
                        logs: [],
                        created_at: '2024-01-01T00:00:00',
                    },
                ];

                mockAxiosInstance.get.mockResolvedValueOnce({ data: mockRuns });

                const result = await runsApi.getAll();

                expect(mockAxiosInstance.get).toHaveBeenCalledWith('/runs');
                expect(result).toEqual(mockRuns);
            });
        });

        describe('getById', () => {
            it('should fetch a run by id', async () => {
                const mockRun = {
                    id: 1,
                    application_id: 1,
                    pipeline_id: 1,
                    status: 'APPROVED',
                    logs: [],
                    created_at: '2024-01-01T00:00:00',
                };

                mockAxiosInstance.get.mockResolvedValueOnce({ data: mockRun });

                const result = await runsApi.getById(1);

                expect(mockAxiosInstance.get).toHaveBeenCalledWith('/runs/1');
                expect(result).toEqual(mockRun);
            });
        });

        describe('create', () => {
            it('should create a new run', async () => {
                const runData = {
                    application_id: 1,
                    pipeline_id: 1,
                };

                const createdRun = {
                    id: 1,
                    ...runData,
                    status: 'APPROVED',
                    logs: [],
                    created_at: '2024-01-01T00:00:00',
                };

                mockAxiosInstance.post.mockResolvedValueOnce({ data: createdRun });

                const result = await runsApi.create(runData);

                expect(mockAxiosInstance.post).toHaveBeenCalledWith('/runs', runData);
                expect(result).toEqual(createdRun);
            });
        });
    });
});

