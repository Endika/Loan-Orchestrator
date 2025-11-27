import React, { useState, useEffect } from 'react';
import { applicationsApi, pipelinesApi, runsApi, Application, Pipeline, Run } from '../services/api';
import '../App.css';

const RunPanel: React.FC = () => {
  const [applications, setApplications] = useState<Application[]>([]);
  const [pipelines, setPipelines] = useState<Pipeline[]>([]);
  const [runs, setRuns] = useState<Run[]>([]);
  const [selectedApplicationId, setSelectedApplicationId] = useState<number | ''>('');
  const [selectedPipelineId, setSelectedPipelineId] = useState<number | ''>('');
  const [selectedRun, setSelectedRun] = useState<Run | null>(null);
  const [loading, setLoading] = useState(false);
  const [showCreateForm, setShowCreateForm] = useState(false);
  const [newApplication, setNewApplication] = useState({
    applicant_name: '',
    amount: 0,
    monthly_income: 0,
    declared_debts: 0,
    country: 'ES',
    loan_purpose: '',
  });

  useEffect(() => {
    loadData();
  }, []);

  const loadData = async () => {
    try {
      const [apps, pipes, runData] = await Promise.all([
        applicationsApi.getAll(),
        pipelinesApi.getAll(),
        runsApi.getAll(),
      ]);
      setApplications(apps);
      setPipelines(pipes);
      setRuns(runData);
    } catch (error) {
      console.error('Failed to load data:', error);
      alert('Failed to load data');
    }
  };

  const handleCreateApplication = async () => {
    if (!newApplication.applicant_name || !newApplication.loan_purpose) {
      alert('Please fill in all required fields');
      return;
    }

    try {
      await applicationsApi.create(newApplication);
      await loadData();
      setShowCreateForm(false);
      setNewApplication({
        applicant_name: '',
        amount: 0,
        monthly_income: 0,
        declared_debts: 0,
        country: 'ES',
        loan_purpose: '',
      });
      alert('Application created successfully');
    } catch (error) {
      console.error('Failed to create application:', error);
      alert('Failed to create application');
    }
  };

  const handleRunPipeline = async () => {
    if (!selectedApplicationId || !selectedPipelineId) {
      alert('Please select both an application and a pipeline');
      return;
    }

    setLoading(true);
    try {
      const run = await runsApi.create({
        application_id: selectedApplicationId as number,
        pipeline_id: selectedPipelineId as number,
      });
      await loadData();
      setSelectedRun(run);
      alert('Pipeline run completed!');
    } catch (error: any) {
      console.error('Failed to run pipeline:', error);
      alert(`Failed to run pipeline: ${error.response?.data?.detail || error.message}`);
    } finally {
      setLoading(false);
    }
  };

  const handleSelectRun = async (id: number) => {
    try {
      const run = await runsApi.getById(id);
      setSelectedRun(run);
    } catch (error) {
      console.error('Failed to load run:', error);
      alert('Failed to load run');
    }
  };

  const getStatusBadgeClass = (status: string) => {
    switch (status) {
      case 'APPROVED':
        return 'status-badge status-approved';
      case 'REJECTED':
        return 'status-badge status-rejected';
      case 'NEEDS_REVIEW':
        return 'status-badge status-needs-review';
      default:
        return 'status-badge';
    }
  };

  return (
    <div>
      <div className="card">
        <h2>Run Panel</h2>

        <div style={{ marginBottom: '20px' }}>
          <h3>Create Application</h3>
          {!showCreateForm ? (
            <button className="button" onClick={() => setShowCreateForm(true)}>
              + Create New Application
            </button>
          ) : (
            <div style={{ border: '1px solid #ddd', padding: '15px', borderRadius: '4px' }}>
              <div className="form-group">
                <label>Applicant Name *</label>
                <input
                  type="text"
                  value={newApplication.applicant_name}
                  onChange={(e) => setNewApplication({ ...newApplication, applicant_name: e.target.value })}
                />
              </div>
              <div className="form-group">
                <label>Amount</label>
                <input
                  type="number"
                  value={newApplication.amount}
                  onChange={(e) => setNewApplication({ ...newApplication, amount: parseFloat(e.target.value) || 0 })}
                />
              </div>
              <div className="form-group">
                <label>Monthly Income</label>
                <input
                  type="number"
                  value={newApplication.monthly_income}
                  onChange={(e) => setNewApplication({ ...newApplication, monthly_income: parseFloat(e.target.value) || 0 })}
                />
              </div>
              <div className="form-group">
                <label>Declared Debts</label>
                <input
                  type="number"
                  value={newApplication.declared_debts}
                  onChange={(e) => setNewApplication({ ...newApplication, declared_debts: parseFloat(e.target.value) || 0 })}
                />
              </div>
              <div className="form-group">
                <label>Country</label>
                <select
                  value={newApplication.country}
                  onChange={(e) => setNewApplication({ ...newApplication, country: e.target.value })}
                >
                  <option value="ES">ES</option>
                  <option value="FR">FR</option>
                  <option value="DE">DE</option>
                  <option value="OTHER">OTHER</option>
                </select>
              </div>
              <div className="form-group">
                <label>Loan Purpose *</label>
                <textarea
                  value={newApplication.loan_purpose}
                  onChange={(e) => setNewApplication({ ...newApplication, loan_purpose: e.target.value })}
                />
              </div>
              <button className="button button-success" onClick={handleCreateApplication}>
                Create Application
              </button>
              <button
                className="button button-secondary"
                onClick={() => setShowCreateForm(false)}
                style={{ marginLeft: '10px' }}
              >
                Cancel
              </button>
            </div>
          )}
        </div>

        <div style={{ marginBottom: '20px' }}>
          <h3>Run Pipeline</h3>
          <div className="form-group">
            <label>Select Application</label>
            <select
              value={selectedApplicationId}
              onChange={(e) => setSelectedApplicationId(e.target.value ? parseInt(e.target.value) : '')}
            >
              <option value="">Select an application...</option>
              {applications.map((app) => (
                <option key={app.id} value={app.id}>
                  {app.applicant_name} - {app.amount}€ - {app.country}
                </option>
              ))}
            </select>
          </div>
          <div className="form-group">
            <label>Select Pipeline</label>
            <select
              value={selectedPipelineId}
              onChange={(e) => setSelectedPipelineId(e.target.value ? parseInt(e.target.value) : '')}
            >
              <option value="">Select a pipeline...</option>
              {pipelines.map((pipeline) => (
                <option key={pipeline.id} value={pipeline.id}>
                  {pipeline.name}
                </option>
              ))}
            </select>
          </div>
          <button className="button button-success" onClick={handleRunPipeline} disabled={loading}>
            {loading ? 'Running...' : 'Run Pipeline'}
          </button>
        </div>
      </div>

      <div className="card">
        <h2>Run History</h2>
        <div style={{ marginBottom: '20px' }}>
          {runs.length === 0 ? (
            <p>No runs yet. Create and run a pipeline to see results.</p>
          ) : (
            runs.map((run) => {
              const application = applications.find((app) => app.id === run.application_id);
              const pipeline = pipelines.find((p) => p.id === run.pipeline_id);
              return (
                <div
                  key={run.id}
                  style={{
                    border: '1px solid #ddd',
                    padding: '10px',
                    marginBottom: '10px',
                    borderRadius: '4px',
                    cursor: 'pointer',
                  }}
                  onClick={() => handleSelectRun(run.id)}
                >
                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                    <div>
                      <strong>Run #{run.id}</strong> - {application?.applicant_name || 'Unknown'} -{' '}
                      {pipeline?.name || 'Unknown Pipeline'}
                      <span className={getStatusBadgeClass(run.status)}>{run.status}</span>
                    </div>
                    <small>{new Date(run.created_at).toLocaleString()}</small>
                  </div>
                </div>
              );
            })
          )}
        </div>
      </div>

      {selectedRun && (
        <div className="card">
          <h2>Run Details #{selectedRun.id}</h2>
          <div style={{ marginBottom: '15px' }}>
            <strong>Status:</strong>{' '}
            <span className={getStatusBadgeClass(selectedRun.status)}>{selectedRun.status}</span>
          </div>
          <h3>Logs</h3>
          <div className="logs">
            {selectedRun.logs.map((log, index) => (
              <div key={index} className={`log-entry ${log.status}`}>
                <div>
                  <strong>{log.step_type}</strong> - {log.status.toUpperCase()}
                </div>
                {log.message && <div>{log.message}</div>}
                <div style={{ marginTop: '5px', fontSize: '11px', color: '#666' }}>
                  <pre>{JSON.stringify(log.output, null, 2)}</pre>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
};

export default RunPanel;

