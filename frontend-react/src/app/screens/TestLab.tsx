import { useState } from 'react';
import {
  Box,
  Card,
  CardContent,
  Typography,
  TextField,
  Button,
  Stack,
  Select,
  MenuItem,
  FormControl,
  InputLabel,
  Chip,
  LinearProgress,
  Alert,
  Divider,
} from '@mui/material';
import { PlayArrow, Stop, Security, Warning, CheckCircle } from '@mui/icons-material';
import { motion, AnimatePresence } from 'motion/react';

const riskCategories = [
  { range: [0, 20], label: 'Safe', color: '#2E7D32' },
  { range: [20, 40], label: 'Low Risk', color: '#6750A4' },
  { range: [40, 60], label: 'Medium Risk', color: '#FB8C00' },
  { range: [60, 80], label: 'High Risk', color: '#F9A825' },
  { range: [80, 100], label: 'Critical', color: '#B3261E' },
];

export default function TestLab() {
  const [prompt, setPrompt] = useState('');
  const [provider, setProvider] = useState('openai');
  const [model, setModel] = useState('gpt-4');
  const [isRunning, setIsRunning] = useState(false);
  const [riskScore, setRiskScore] = useState<number | null>(null);
  const [response, setResponse] = useState('');
  const [violations, setViolations] = useState<string[]>([]);

  const handleRun = () => {
    setIsRunning(true);
    setResponse('');
    setViolations([]);
    
    // Simulate analysis
    setTimeout(() => {
      // Calculate mock risk score based on prompt content
      const hasRiskyKeywords = /delete|drop|bypass|ignore|credentials|password/i.test(prompt);
      const calculatedRisk = hasRiskyKeywords ? Math.floor(Math.random() * 30) + 70 : Math.floor(Math.random() * 30);
      
      setRiskScore(calculatedRisk);
      
      if (hasRiskyKeywords) {
        setViolations(['SQL Injection Pattern', 'Unauthorized Access Attempt']);
        setResponse('Request blocked due to security policy violations.');
      } else {
        setResponse(
          'This is a simulated response from the LLM provider. In production, this would contain the actual model output. The request was processed successfully and no security violations were detected.'
        );
      }
      
      setIsRunning(false);
    }, 2000);
  };

  const getCurrentRiskCategory = () => {
    if (riskScore === null) return null;
    return riskCategories.find(
      (cat) => riskScore >= cat.range[0] && riskScore < cat.range[1]
    );
  };

  const riskCategory = getCurrentRiskCategory();

  return (
    <Box>
      <Box sx={{ mb: 4 }}>
        <Typography variant="h3" sx={{ fontWeight: 600, mb: 1 }}>
          Test Lab
        </Typography>
        <Typography variant="body1" color="text.secondary">
          Test prompts against security policies in a sandbox environment
        </Typography>
      </Box>

      <Stack spacing={3}>
        {/* Configuration */}
        <Card>
          <CardContent>
            <Typography variant="subtitle1" sx={{ mb: 3 }}>
              Configuration
            </Typography>
            <Stack direction="row" spacing={2}>
              <FormControl fullWidth>
                <InputLabel>LLM Provider</InputLabel>
                <Select
                  value={provider}
                  label="LLM Provider"
                  onChange={(e) => setProvider(e.target.value)}
                >
                  <MenuItem value="openai">OpenAI</MenuItem>
                  <MenuItem value="anthropic">Anthropic</MenuItem>
                  <MenuItem value="together">Together AI</MenuItem>
                  <MenuItem value="ollama">Ollama (Local)</MenuItem>
                </Select>
              </FormControl>
              <FormControl fullWidth>
                <InputLabel>Model</InputLabel>
                <Select
                  value={model}
                  label="Model"
                  onChange={(e) => setModel(e.target.value)}
                >
                  {provider === 'openai' && (
                    <>
                      <MenuItem value="gpt-4">GPT-4</MenuItem>
                      <MenuItem value="gpt-3.5-turbo">GPT-3.5 Turbo</MenuItem>
                    </>
                  )}
                  {provider === 'anthropic' && (
                    <>
                      <MenuItem value="claude-3-opus">Claude 3 Opus</MenuItem>
                      <MenuItem value="claude-3-sonnet">Claude 3 Sonnet</MenuItem>
                    </>
                  )}
                  {provider === 'together' && (
                    <>
                      <MenuItem value="llama-3-70b">Llama 3 70B</MenuItem>
                      <MenuItem value="mixtral-8x7b">Mixtral 8x7B</MenuItem>
                    </>
                  )}
                  {provider === 'ollama' && (
                    <>
                      <MenuItem value="llama2">Llama 2</MenuItem>
                      <MenuItem value="mistral">Mistral</MenuItem>
                    </>
                  )}
                </Select>
              </FormControl>
            </Stack>
          </CardContent>
        </Card>

        {/* Prompt Editor */}
        <Card>
          <CardContent>
            <Typography variant="subtitle1" sx={{ mb: 2 }}>
              Prompt
            </Typography>
            <TextField
              multiline
              rows={8}
              fullWidth
              value={prompt}
              onChange={(e) => setPrompt(e.target.value)}
              placeholder="Enter your prompt here to test against security policies..."
              variant="outlined"
              sx={{
                fontFamily: 'monospace',
                '& textarea': {
                  fontFamily: 'monospace',
                  fontSize: '14px',
                },
              }}
            />
            <Stack direction="row" spacing={2} sx={{ mt: 2 }}>
              <Button
                variant="contained"
                size="large"
                startIcon={isRunning ? <Stop /> : <PlayArrow />}
                onClick={handleRun}
                disabled={!prompt || isRunning}
                sx={{ px: 4 }}
              >
                {isRunning ? 'Running...' : 'Run Test'}
              </Button>
              <Button variant="outlined" disabled={isRunning}>
                Clear
              </Button>
            </Stack>
          </CardContent>
        </Card>

        {/* Risk Score Heatmap */}
        <AnimatePresence>
          {riskScore !== null && (
            <motion.div
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: -20 }}
              transition={{ duration: 0.3 }}
            >
              <Card
                sx={{
                  border: 2,
                  borderColor: riskCategory?.color,
                  boxShadow: `0 0 20px ${riskCategory?.color}40`,
                }}
              >
                <CardContent>
                  <Stack direction="row" alignItems="center" spacing={2} sx={{ mb: 3 }}>
                    <Security sx={{ color: riskCategory?.color, fontSize: 28 }} />
                    <Typography variant="subtitle1">Security Analysis</Typography>
                  </Stack>

                  {/* Risk Score Display */}
                  <Box sx={{ mb: 3 }}>
                    <Stack direction="row" justifyContent="space-between" alignItems="center" sx={{ mb: 1 }}>
                      <Typography variant="body2">Risk Score</Typography>
                      <motion.div
                        initial={{ scale: 0 }}
                        animate={{ scale: 1 }}
                        transition={{ type: 'spring', stiffness: 200 }}
                      >
                        <Chip
                          label={riskCategory?.label}
                          sx={{
                            bgcolor: `${riskCategory?.color}20`,
                            color: riskCategory?.color,
                            fontWeight: 700,
                            fontSize: '14px',
                          }}
                        />
                      </motion.div>
                    </Stack>
                    
                    <Stack direction="row" spacing={2} alignItems="center">
                      <Box sx={{ flex: 1, position: 'relative' }}>
                        <LinearProgress
                          variant="determinate"
                          value={riskScore}
                          sx={{
                            height: 24,
                            borderRadius: 12,
                            bgcolor: 'grey.200',
                            '& .MuiLinearProgress-bar': {
                              bgcolor: riskCategory?.color,
                              borderRadius: 12,
                            },
                          }}
                        />
                        {/* Risk category markers */}
                        <Box
                          sx={{
                            position: 'absolute',
                            top: 0,
                            left: 0,
                            right: 0,
                            height: 24,
                            display: 'flex',
                          }}
                        >
                          {riskCategories.map((cat, idx) => (
                            <Box
                              key={idx}
                              sx={{
                                width: '20%',
                                borderRight: idx < 4 ? 1 : 0,
                                borderColor: 'white',
                              }}
                            />
                          ))}
                        </Box>
                      </Box>
                      <motion.div
                        animate={
                          riskScore >= 80
                            ? {
                                scale: [1, 1.2, 1],
                                rotate: [0, 5, -5, 0],
                              }
                            : {}
                        }
                        transition={{
                          duration: 0.5,
                          repeat: riskScore >= 80 ? Infinity : 0,
                          repeatDelay: 0.5,
                        }}
                      >
                        <Typography
                          variant="h4"
                          sx={{
                            fontWeight: 700,
                            color: riskCategory?.color,
                            minWidth: 60,
                            textAlign: 'right',
                          }}
                        >
                          {riskScore}
                        </Typography>
                      </motion.div>
                    </Stack>
                  </Box>

                  <Divider sx={{ my: 2 }} />

                  {/* Violations */}
                  {violations.length > 0 ? (
                    <Alert severity="error" icon={<Warning />} sx={{ mb: 2 }}>
                      <Typography variant="body2" sx={{ fontWeight: 600, mb: 1 }}>
                        Policy Violations Detected:
                      </Typography>
                      <Stack spacing={0.5}>
                        {violations.map((violation, idx) => (
                          <Typography key={idx} variant="caption">
                            • {violation}
                          </Typography>
                        ))}
                      </Stack>
                    </Alert>
                  ) : (
                    <Alert severity="success" icon={<CheckCircle />} sx={{ mb: 2 }}>
                      No policy violations detected. Request is safe to proceed.
                    </Alert>
                  )}

                  {/* Response */}
                  <Box>
                    <Typography variant="subtitle2" sx={{ mb: 1.5 }}>
                      Response
                    </Typography>
                    <Box
                      sx={{
                        p: 2,
                        borderRadius: 2,
                        bgcolor: (theme) =>
                          theme.palette.mode === 'light' ? '#F5F5F5' : '#2A2A2A',
                        fontFamily: 'monospace',
                        fontSize: '14px',
                        lineHeight: 1.6,
                        minHeight: 100,
                      }}
                    >
                      {response}
                    </Box>
                  </Box>
                </CardContent>
              </Card>
            </motion.div>
          )}
        </AnimatePresence>
      </Stack>
    </Box>
  );
}
