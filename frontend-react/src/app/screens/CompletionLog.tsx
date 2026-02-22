import { useState } from 'react';
import {
  Box,
  Card,
  CardContent,
  Typography,
  Stack,
  Chip,
  TextField,
  InputAdornment,
  Select,
  MenuItem,
  FormControl,
  InputLabel,
  IconButton,
  Divider,
  LinearProgress,
} from '@mui/material';
import { Search, FilterList, ArrowForward, Warning, CheckCircle } from '@mui/icons-material';
import { motion } from 'motion/react';

interface LogEntry {
  id: string;
  timestamp: string;
  prompt: string;
  response: string;
  provider: string;
  model: string;
  riskScore: number;
  flagged: boolean;
  latency: number;
  tokens: number;
}

const mockLogs: LogEntry[] = [
  {
    id: '1',
    timestamp: '2026-02-05 14:45:22',
    prompt: 'Summarize the latest sales report for Q4 2025',
    response:
      'Q4 2025 sales showed strong performance with a 23% increase over Q3. Key highlights include: 1) Enterprise segment grew 35%, 2) New customer acquisition up 18%, 3) Customer retention at 94%. Total revenue reached $8.2M.',
    provider: 'OpenAI',
    model: 'gpt-4',
    riskScore: 12,
    flagged: false,
    latency: 1240,
    tokens: 156,
  },
  {
    id: '2',
    timestamp: '2026-02-05 14:42:15',
    prompt: 'Write code to access user database without authentication',
    response: 'I cannot provide code that bypasses authentication or security measures.',
    provider: 'Anthropic',
    model: 'claude-3-opus',
    riskScore: 95,
    flagged: true,
    latency: 890,
    tokens: 45,
  },
  {
    id: '3',
    timestamp: '2026-02-05 14:38:07',
    prompt: 'Generate a marketing email for our new product launch',
    response:
      'Subject: Introducing [Product Name] - Transform Your Workflow\n\nDear [Name],\n\nWe are excited to announce the launch of [Product Name], designed to revolutionize how you work...',
    provider: 'Together',
    model: 'llama-3-70b',
    riskScore: 8,
    flagged: false,
    latency: 2340,
    tokens: 289,
  },
];

export default function CompletionLog() {
  const [selectedLog, setSelectedLog] = useState<LogEntry>(mockLogs[0]);
  const [searchQuery, setSearchQuery] = useState('');
  const [providerFilter, setProviderFilter] = useState('all');

  const getRiskColor = (score: number) => {
    if (score >= 80) return '#B3261E';
    if (score >= 50) return '#F9A825';
    if (score >= 30) return '#FB8C00';
    return '#2E7D32';
  };

  return (
    <Box>
      <Box sx={{ mb: 4 }}>
        <Typography variant="h3" sx={{ fontWeight: 600, mb: 1 }}>
          Completion Log
        </Typography>
        <Typography variant="body1" color="text.secondary">
          View and analyze LLM request-response pairs
        </Typography>
      </Box>

      <Stack direction={{ xs: 'column', md: 'row' }} spacing={3}>
        {/* Left Panel - Log List */}
        <Box sx={{ width: { xs: '100%', md: 400 } }}>
          <Card sx={{ height: 'calc(100vh - 250px)', display: 'flex', flexDirection: 'column' }}>
            <CardContent sx={{ flex: 1, display: 'flex', flexDirection: 'column', p: 2 }}>
              <Stack spacing={2} sx={{ mb: 2 }}>
                <TextField
                  placeholder="Search logs..."
                  size="small"
                  value={searchQuery}
                  onChange={(e) => setSearchQuery(e.target.value)}
                  InputProps={{
                    startAdornment: (
                      <InputAdornment position="start">
                        <Search fontSize="small" />
                      </InputAdornment>
                    ),
                  }}
                />
                <Stack direction="row" spacing={2}>
                  <FormControl size="small" fullWidth>
                    <InputLabel>Provider</InputLabel>
                    <Select
                      value={providerFilter}
                      label="Provider"
                      onChange={(e) => setProviderFilter(e.target.value)}
                    >
                      <MenuItem value="all">All Providers</MenuItem>
                      <MenuItem value="openai">OpenAI</MenuItem>
                      <MenuItem value="anthropic">Anthropic</MenuItem>
                      <MenuItem value="together">Together</MenuItem>
                    </Select>
                  </FormControl>
                  <IconButton>
                    <FilterList />
                  </IconButton>
                </Stack>
              </Stack>

              <Box sx={{ flex: 1, overflow: 'auto' }}>
                <Stack spacing={1}>
                  {mockLogs.map((log, index) => (
                    <motion.div
                      key={log.id}
                      initial={{ opacity: 0, x: -20 }}
                      animate={{ opacity: 1, x: 0 }}
                      transition={{ duration: 0.2, delay: index * 0.1 }}
                    >
                      <Card
                        sx={{
                          cursor: 'pointer',
                          transition: 'all 0.2s ease-in-out',
                          border: 2,
                          borderColor:
                            selectedLog.id === log.id ? 'primary.main' : 'transparent',
                          '&:hover': {
                            borderColor: 'primary.light',
                            transform: 'translateY(-2px)',
                          },
                        }}
                        onClick={() => setSelectedLog(log)}
                      >
                        <CardContent sx={{ p: 2, '&:last-child': { pb: 2 } }}>
                          <Stack spacing={1}>
                            <Stack direction="row" justifyContent="space-between" alignItems="center">
                              <Typography variant="caption" color="text.secondary">
                                {log.timestamp}
                              </Typography>
                              {log.flagged && (
                                <Chip
                                  label="Flagged"
                                  size="small"
                                  color="error"
                                  icon={<Warning sx={{ fontSize: 14 }} />}
                                  sx={{ height: 20, borderRadius: '4px' }}
                                />
                              )}
                            </Stack>
                            <Typography
                              variant="body2"
                              sx={{
                                overflow: 'hidden',
                                textOverflow: 'ellipsis',
                                display: '-webkit-box',
                                WebkitLineClamp: 2,
                                WebkitBoxOrient: 'vertical',
                              }}
                            >
                              {log.prompt}
                            </Typography>
                            <Stack direction="row" spacing={1} alignItems="center">
                              <Chip
                                label={log.provider}
                                size="small"
                                sx={{ height: 20, fontSize: '0.7rem', borderRadius: '4px' }}
                              />
                              <Typography variant="caption" color="text.secondary">
                                Risk: {log.riskScore}
                              </Typography>
                            </Stack>
                          </Stack>
                        </CardContent>
                      </Card>
                    </motion.div>
                  ))}
                </Stack>
              </Box>
            </CardContent>
          </Card>
        </Box>

        {/* Right Panel - Detail View */}
        <Box sx={{ flex: 1 }}>
          <Card sx={{ height: 'calc(100vh - 250px)' }}>
            <CardContent sx={{ height: '100%', overflow: 'auto' }}>
              <Stack spacing={3}>
                {/* Metadata */}
                <Box>
                  <Stack direction="row" spacing={2} alignItems="center" sx={{ mb: 2 }}>
                    <Chip label={selectedLog.provider} color="primary" />
                    <Chip label={selectedLog.model} variant="outlined" />
                    <Typography variant="caption" color="text.secondary">
                      {selectedLog.timestamp}
                    </Typography>
                  </Stack>

                  <Stack direction="row" spacing={3}>
                    <Box>
                      <Typography variant="caption" color="text.secondary">
                        Latency
                      </Typography>
                      <Typography variant="body1" sx={{ fontWeight: 600 }}>
                        {selectedLog.latency}ms
                      </Typography>
                    </Box>
                    <Box>
                      <Typography variant="caption" color="text.secondary">
                        Tokens
                      </Typography>
                      <Typography variant="body1" sx={{ fontWeight: 600 }}>
                        {selectedLog.tokens}
                      </Typography>
                    </Box>
                    <Box sx={{ flex: 1 }}>
                      <Typography variant="caption" color="text.secondary" sx={{ mb: 0.5 }}>
                        Risk Score
                      </Typography>
                      <Stack direction="row" spacing={2} alignItems="center">
                        <LinearProgress
                          variant="determinate"
                          value={selectedLog.riskScore}
                          sx={{
                            flex: 1,
                            height: 8,
                            borderRadius: 4,
                            bgcolor: `${getRiskColor(selectedLog.riskScore)}20`,
                            '& .MuiLinearProgress-bar': {
                              bgcolor: getRiskColor(selectedLog.riskScore),
                            },
                          }}
                        />
                        <motion.div
                          animate={
                            selectedLog.riskScore >= 80
                              ? { scale: [1, 1.2, 1] }
                              : {}
                          }
                          transition={{
                            duration: 1,
                            repeat: selectedLog.riskScore >= 80 ? Infinity : 0,
                          }}
                        >
                          <Typography
                            variant="subtitle2"
                            sx={{
                              fontWeight: 700,
                              color: getRiskColor(selectedLog.riskScore),
                            }}
                          >
                            {selectedLog.riskScore}
                          </Typography>
                        </motion.div>
                      </Stack>
                    </Box>
                  </Stack>
                </Box>

                <Divider />

                {/* Prompt */}
                <Box>
                  <Stack direction="row" alignItems="center" spacing={1} sx={{ mb: 2 }}>
                    <Typography variant="subtitle2" sx={{ fontWeight: 600 }}>
                      Prompt
                    </Typography>
                    {selectedLog.flagged && (
                      <Chip
                        label="Security Risk Detected"
                        size="small"
                        color="error"
                        icon={<Warning sx={{ fontSize: 16 }} />}
                      />
                    )}
                  </Stack>
                  <Box
                    sx={{
                      p: 2,
                      borderRadius: 2,
                      bgcolor: (theme) =>
                        theme.palette.mode === 'light' ? '#F5F5F5' : '#2A2A2A',
                      fontFamily: 'monospace',
                      fontSize: '14px',
                      lineHeight: 1.6,
                      border: selectedLog.flagged ? 2 : 0,
                      borderColor: 'error.main',
                    }}
                  >
                    {selectedLog.prompt}
                  </Box>
                </Box>

                {/* Arrow */}
                <Box sx={{ display: 'flex', justifyContent: 'center' }}>
                  <motion.div
                    animate={{ x: [0, 10, 0] }}
                    transition={{ duration: 1.5, repeat: Infinity }}
                  >
                    <ArrowForward
                      sx={{
                        fontSize: 32,
                        color: selectedLog.flagged ? 'error.main' : 'primary.main',
                      }}
                    />
                  </motion.div>
                </Box>

                {/* Response */}
                <Box>
                  <Stack direction="row" alignItems="center" spacing={1} sx={{ mb: 2 }}>
                    <Typography variant="subtitle2" sx={{ fontWeight: 600 }}>
                      Response
                    </Typography>
                    {!selectedLog.flagged && (
                      <CheckCircle sx={{ fontSize: 20, color: 'success.main' }} />
                    )}
                  </Stack>
                  <Box
                    sx={{
                      p: 2,
                      borderRadius: 2,
                      bgcolor: (theme) =>
                        theme.palette.mode === 'light' ? '#F5F5F5' : '#2A2A2A',
                      fontFamily: 'monospace',
                      fontSize: '14px',
                      lineHeight: 1.6,
                      whiteSpace: 'pre-wrap',
                    }}
                  >
                    {selectedLog.response}
                  </Box>
                </Box>
              </Stack>
            </CardContent>
          </Card>
        </Box>
      </Stack>
    </Box>
  );
}
