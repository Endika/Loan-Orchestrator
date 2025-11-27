import React, { useState, useEffect } from 'react';
import { pipelinesApi, Pipeline, PipelineStep, TerminalRule } from '../services/api';
import '../App.css';

const STEP_TYPES = ['dti_rule', 'amount_policy', 'risk_scoring', 'sentiment_check'];

const PipelineBuilder: React.FC = () => {
  const [pipelines, setPipelines] = useState<Pipeline[]>([]);
  const [selectedPipeline, setSelectedPipeline] = useState<Pipeline | null>(null);
  const [name, setName] = useState('');
  const [steps, setSteps] = useState<PipelineStep[]>([]);
  const [terminalRules, setTerminalRules] = useState<TerminalRule[]>([]);
  const [loading, setLoading] = useState(false);
  const [editingStep, setEditingStep] = useState<number | null>(null);
  const [editingRule, setEditingRule] = useState<number | null>(null);

  useEffect(() => {
    loadPipelines();
  }, []);

  const loadPipelines = async () => {
    try {
      const data = await pipelinesApi.getAll();
      setPipelines(data);
    } catch (error) {
      console.error('Failed to load pipelines:', error);
      alert('Failed to load pipelines');
    }
  };

  const handleCreateNew = () => {
    setSelectedPipeline(null);
    setName('');
    setSteps([]);
    setTerminalRules([
      { condition: 'dti_rule.failed OR amount_policy.failed', status: 'REJECTED' },
      { condition: 'risk_scoring.risk <= risk_scoring.approve_threshold', status: 'APPROVED' },
      { condition: 'true', status: 'NEEDS_REVIEW' },
    ]);
  };

  const handleSelectPipeline = async (id: number) => {
    try {
      const pipeline = await pipelinesApi.getById(id);
      setSelectedPipeline(pipeline);
      setName(pipeline.name);
      setSteps(pipeline.steps);
      setTerminalRules(pipeline.terminal_rules);
    } catch (error) {
      console.error('Failed to load pipeline:', error);
      alert('Failed to load pipeline');
    }
  };

  const handleSave = async () => {
    if (!name.trim()) {
      alert('Pipeline name is required');
      return;
    }

    setLoading(true);
    try {
      if (selectedPipeline) {
        await pipelinesApi.update(selectedPipeline.id, { name, steps, terminal_rules: terminalRules });
        alert('Pipeline updated successfully');
      } else {
        await pipelinesApi.create({ name, steps, terminal_rules: terminalRules });
        alert('Pipeline created successfully');
      }
      await loadPipelines();
      handleCreateNew();
    } catch (error) {
      console.error('Failed to save pipeline:', error);
      alert('Failed to save pipeline');
    } finally {
      setLoading(false);
    }
  };

  const handleDelete = async (id: number) => {
    if (!confirm('Are you sure you want to delete this pipeline?')) return;

    try {
      await pipelinesApi.delete(id);
      await loadPipelines();
      if (selectedPipeline?.id === id) {
        handleCreateNew();
      }
    } catch (error) {
      console.error('Failed to delete pipeline:', error);
      alert('Failed to delete pipeline');
    }
  };

  const addStep = () => {
    setSteps([...steps, { step_type: 'dti_rule', params: {} }]);
  };

  const removeStep = (index: number) => {
    setSteps(steps.filter((_, i) => i !== index));
  };

  const updateStep = (index: number, step: PipelineStep) => {
    const newSteps = [...steps];
    newSteps[index] = step;
    setSteps(newSteps);
  };

  const addRule = () => {
    setTerminalRules([...terminalRules, { condition: 'true', status: 'NEEDS_REVIEW' }]);
  };

  const removeRule = (index: number) => {
    setTerminalRules(terminalRules.filter((_, i) => i !== index));
  };

  const updateRule = (index: number, rule: TerminalRule) => {
    const newRules = [...terminalRules];
    newRules[index] = rule;
    setTerminalRules(newRules);
  };

  const getDefaultParams = (stepType: string): Record<string, any> => {
    switch (stepType) {
      case 'dti_rule':
        return { max_dti: 0.40 };
      case 'amount_policy':
        return { caps: { ES: 30000, FR: 25000, DE: 35000, OTHER: 20000 } };
      case 'risk_scoring':
        return { approve_threshold: 45 };
      case 'sentiment_check':
        return { risky_keywords: ['gambling', 'crypto', 'speculation'] };
      default:
        return {};
    }
  };

  return (
    <div>
      <div className="card">
        <h2>Pipeline Builder</h2>
        <div style={{ display: 'flex', gap: '10px', marginBottom: '20px' }}>
          <button className="button button-success" onClick={handleCreateNew}>
            New Pipeline
          </button>
          <select
            onChange={(e) => {
              if (e.target.value) {
                handleSelectPipeline(parseInt(e.target.value));
              }
            }}
            value={selectedPipeline?.id || ''}
          >
            <option value="">Select existing pipeline...</option>
            {pipelines.map((p) => (
              <option key={p.id} value={p.id}>
                {p.name}
              </option>
            ))}
          </select>
        </div>

        <div className="form-group">
          <label>Pipeline Name</label>
          <input
            type="text"
            value={name}
            onChange={(e) => setName(e.target.value)}
            placeholder="Enter pipeline name"
          />
        </div>

        <div style={{ marginBottom: '20px' }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '10px' }}>
            <h3>Steps</h3>
            <button className="button button-small" onClick={addStep}>
              + Add Step
            </button>
          </div>
          {steps.map((step, index) => (
            <div key={index} className="step-item">
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                <h4>Step {index + 1}: {step.step_type}</h4>
                <button className="button button-small button-danger" onClick={() => removeStep(index)}>
                  Remove
                </button>
              </div>
              <div className="form-group">
                <label>Step Type</label>
                <select
                  value={step.step_type}
                  onChange={(e) => {
                    const newStep = {
                      ...step,
                      step_type: e.target.value,
                      params: getDefaultParams(e.target.value),
                    };
                    updateStep(index, newStep);
                  }}
                >
                  {STEP_TYPES.map((type) => (
                    <option key={type} value={type}>
                      {type}
                    </option>
                  ))}
                </select>
              </div>
              <div className="form-group">
                <label>Parameters (JSON)</label>
                <textarea
                  value={JSON.stringify(step.params, null, 2)}
                  onChange={(e) => {
                    try {
                      const params = JSON.parse(e.target.value);
                      updateStep(index, { ...step, params });
                    } catch (err) {
                      // Invalid JSON, don't update
                    }
                  }}
                />
              </div>
            </div>
          ))}
        </div>

        <div style={{ marginBottom: '20px' }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '10px' }}>
            <h3>Terminal Rules</h3>
            <button className="button button-small" onClick={addRule}>
              + Add Rule
            </button>
          </div>
          {terminalRules.map((rule, index) => (
            <div key={index} className="rule-item">
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                <h4>Rule {index + 1}</h4>
                <button className="button button-small button-danger" onClick={() => removeRule(index)}>
                  Remove
                </button>
              </div>
              <div className="form-group">
                <label>Condition</label>
                <input
                  type="text"
                  value={rule.condition}
                  onChange={(e) => updateRule(index, { ...rule, condition: e.target.value })}
                  placeholder="e.g., dti_rule.failed OR amount_policy.failed"
                />
              </div>
              <div className="form-group">
                <label>Status</label>
                <select
                  value={rule.status}
                  onChange={(e) => updateRule(index, { ...rule, status: e.target.value })}
                >
                  <option value="APPROVED">APPROVED</option>
                  <option value="REJECTED">REJECTED</option>
                  <option value="NEEDS_REVIEW">NEEDS_REVIEW</option>
                </select>
              </div>
            </div>
          ))}
        </div>

        <button className="button" onClick={handleSave} disabled={loading}>
          {selectedPipeline ? 'Update Pipeline' : 'Create Pipeline'}
        </button>
        {selectedPipeline && (
          <button
            className="button button-danger"
            onClick={() => handleDelete(selectedPipeline.id)}
            style={{ marginLeft: '10px' }}
          >
            Delete Pipeline
          </button>
        )}
      </div>
    </div>
  );
};

export default PipelineBuilder;

