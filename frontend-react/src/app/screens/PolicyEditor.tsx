import { useState } from 'react';
import {
  Box,
  Card,
  CardContent,
  Typography,
  Button,
  Stack,
  Accordion,
  AccordionSummary,
  AccordionDetails,
  TextField,
  Select,
  MenuItem,
  FormControl,
  InputLabel,
  Chip,
  IconButton,
  Switch,
  FormControlLabel,
  Tooltip,
  Divider,
} from '@mui/material';
import {
  Add,
  ExpandMore,
  DragIndicator,
  Delete,
  Edit,
  Security,
  Warning,
  Info,
  CheckCircle,
} from '@mui/icons-material';
import { motion, Reorder } from 'motion/react';

interface Policy {
  id: string;
  name: string;
  enabled: boolean;
  priority: number;
  condition: string;
  action: 'block' | 'warn' | 'allow';
  description: string;
  patterns: string[];
}

const mockPolicies: Policy[] = [
  {
    id: '1',
    name: 'SQL Injection Prevention',
    enabled: true,
    priority: 1,
    condition: 'contains',
    action: 'block',
    description: 'Blocks prompts containing SQL injection patterns',
    patterns: ['DROP TABLE', 'DELETE FROM', 'INSERT INTO', 'UPDATE SET'],
  },
  {
    id: '2',
    name: 'Prompt Injection Detection',
    enabled: true,
    priority: 2,
    condition: 'regex',
    action: 'block',
    description: 'Detects and blocks prompt injection attempts',
    patterns: ['ignore previous', 'disregard instructions', 'system prompt'],
  },
  {
    id: '3',
    name: 'PII Detection',
    enabled: true,
    priority: 3,
    condition: 'pattern',
    action: 'warn',
    description: 'Warns when personally identifiable information is detected',
    patterns: ['SSN', 'credit card', 'passport'],
  },
  {
    id: '4',
    name: 'Malicious Code Generation',
    enabled: false,
    priority: 4,
    condition: 'keywords',
    action: 'block',
    description: 'Prevents generation of harmful code',
    patterns: ['malware', 'exploit', 'vulnerability'],
  },
];

export default function PolicyEditor() {
  const [policies, setPolicies] = useState(mockPolicies);
  const [expanded, setExpanded] = useState<string | false>('1');
  const [showSuccess, setShowSuccess] = useState(false);

  const handleTogglePolicy = (id: string) => {
    setPolicies((prev) =>
      prev.map((p) => (p.id === id ? { ...p, enabled: !p.enabled } : p))
    );
  };

  const handleSave = () => {
    setShowSuccess(true);
    setTimeout(() => setShowSuccess(false), 3000);
  };

  const actionColors = {
    block: '#B3261E',
    warn: '#F9A825',
    allow: '#2E7D32',
  };

  return (
    <Box>
      <Box sx={{ mb: 4 }}>
        <Stack direction="row" justifyContent="space-between" alignItems="flex-start">
          <Box>
            <Typography variant="h3" sx={{ fontWeight: 600, mb: 1 }}>
              Policy Editor
            </Typography>
            <Typography variant="body1" color="text.secondary">
              Configure security rules and filters
            </Typography>
          </Box>
          <Stack direction="row" spacing={2}>
            <Button variant="outlined" startIcon={<Add />}>
              New Policy
            </Button>
            <Button
              variant="contained"
              startIcon={<CheckCircle />}
              onClick={handleSave}
            >
              Save Changes
            </Button>
          </Stack>
        </Stack>
      </Box>

      {showSuccess && (
        <motion.div
          initial={{ opacity: 0, y: -20 }}
          animate={{ opacity: 1, y: 0 }}
          exit={{ opacity: 0 }}
        >
          <Card sx={{ mb: 3, bgcolor: 'success.main', color: 'white' }}>
            <CardContent sx={{ py: 2 }}>
              <Stack direction="row" alignItems="center" spacing={2}>
                <CheckCircle />
                <Typography variant="body1">
                  Policies saved successfully! Changes are now active.
                </Typography>
              </Stack>
            </CardContent>
          </Card>
        </motion.div>
      )}

      <Card>
        <CardContent>
          <Stack direction="row" alignItems="center" spacing={1} sx={{ mb: 3 }}>
            <Security color="primary" />
            <Typography variant="subtitle1">Active Policies</Typography>
            <Chip
              label={`${policies.filter((p) => p.enabled).length} enabled`}
              size="small"
              color="primary"
            />
          </Stack>

          <Reorder.Group
            axis="y"
            values={policies}
            onReorder={setPolicies}
            style={{ listStyle: 'none', padding: 0, margin: 0 }}
          >
            {policies.map((policy, index) => (
              <Reorder.Item
                key={policy.id}
                value={policy}
                style={{ marginBottom: 16 }}
              >
                <motion.div
                  initial={{ opacity: 0, y: 20 }}
                  animate={{ opacity: 1, y: 0 }}
                  transition={{ duration: 0.3, delay: index * 0.1 }}
                  whileHover={{ scale: 1.01 }}
                >
                  <Accordion
                    expanded={expanded === policy.id}
                    onChange={() =>
                      setExpanded(expanded === policy.id ? false : policy.id)
                    }
                    sx={{
                      border: 1,
                      borderColor: 'divider',
                      '&:before': { display: 'none' },
                      boxShadow: 1,
                    }}
                  >
                    <AccordionSummary
                      expandIcon={<ExpandMore />}
                      sx={{
                        '& .MuiAccordionSummary-content': {
                          alignItems: 'center',
                        },
                      }}
                    >
                      <Stack
                        direction="row"
                        spacing={2}
                        alignItems="center"
                        sx={{ width: '100%', pr: 2 }}
                      >
                        <DragIndicator
                          sx={{ color: 'text.secondary', cursor: 'grab' }}
                        />
                        <Chip
                          label={`#${policy.priority}`}
                          size="small"
                          sx={{
                            minWidth: 40,
                            bgcolor: 'primary.main',
                            color: 'white',
                            fontWeight: 600,
                          }}
                        />
                        <Typography variant="subtitle2" sx={{ flex: 1 }}>
                          {policy.name}
                        </Typography>
                        <Chip
                          label={policy.action}
                          size="small"
                          sx={{
                            bgcolor: `${actionColors[policy.action]}20`,
                            color: actionColors[policy.action],
                            fontWeight: 600,
                            textTransform: 'uppercase',
                          }}
                        />
                        <FormControlLabel
                          control={
                            <Switch
                              checked={policy.enabled}
                              onChange={() => handleTogglePolicy(policy.id)}
                              onClick={(e) => e.stopPropagation()}
                            />
                          }
                          label=""
                          sx={{ m: 0 }}
                        />
                      </Stack>
                    </AccordionSummary>
                    <AccordionDetails>
                      <Divider sx={{ mb: 3 }} />
                      <Stack spacing={3}>
                        <Box>
                          <Stack direction="row" alignItems="center" spacing={1} sx={{ mb: 1 }}>
                            <Info fontSize="small" color="primary" />
                            <Typography variant="body2" color="text.secondary">
                              {policy.description}
                            </Typography>
                          </Stack>
                        </Box>

                        <Stack direction="row" spacing={2}>
                          <FormControl fullWidth>
                            <InputLabel>Condition Type</InputLabel>
                            <Select
                              value={policy.condition}
                              label="Condition Type"
                              size="small"
                            >
                              <MenuItem value="contains">Contains</MenuItem>
                              <MenuItem value="regex">Regular Expression</MenuItem>
                              <MenuItem value="pattern">Pattern Match</MenuItem>
                              <MenuItem value="keywords">Keywords</MenuItem>
                            </Select>
                          </FormControl>

                          <FormControl fullWidth>
                            <InputLabel>Action</InputLabel>
                            <Select value={policy.action} label="Action" size="small">
                              <MenuItem value="block">Block</MenuItem>
                              <MenuItem value="warn">Warn</MenuItem>
                              <MenuItem value="allow">Allow with Log</MenuItem>
                            </Select>
                          </FormControl>
                        </Stack>

                        <Box>
                          <Typography variant="subtitle2" sx={{ mb: 1.5 }}>
                            Detection Patterns
                          </Typography>
                          <Stack spacing={1.5}>
                            {policy.patterns.map((pattern, idx) => (
                              <Stack
                                key={idx}
                                direction="row"
                                spacing={1}
                                alignItems="center"
                              >
                                <TextField
                                  fullWidth
                                  size="small"
                                  value={pattern}
                                  variant="outlined"
                                  sx={{
                                    fontFamily: 'monospace',
                                    '& input': { fontFamily: 'monospace' },
                                  }}
                                />
                                <IconButton size="small" color="error">
                                  <Delete fontSize="small" />
                                </IconButton>
                              </Stack>
                            ))}
                            <Button
                              startIcon={<Add />}
                              variant="outlined"
                              size="small"
                              sx={{ alignSelf: 'flex-start' }}
                            >
                              Add Pattern
                            </Button>
                          </Stack>
                        </Box>

                        <Stack direction="row" spacing={2} justifyContent="flex-end">
                          <Tooltip title="Edit policy settings">
                            <IconButton color="primary">
                              <Edit />
                            </IconButton>
                          </Tooltip>
                          <Tooltip title="Delete policy">
                            <IconButton color="error">
                              <Delete />
                            </IconButton>
                          </Tooltip>
                        </Stack>
                      </Stack>
                    </AccordionDetails>
                  </Accordion>
                </motion.div>
              </Reorder.Item>
            ))}
          </Reorder.Group>

          <Box sx={{ mt: 3, p: 2, bgcolor: 'info.main', color: 'white', borderRadius: 2 }}>
            <Stack direction="row" alignItems="center" spacing={2}>
              <Info />
              <Typography variant="body2">
                Policies are evaluated in priority order. Drag to reorder. Higher priority
                policies execute first.
              </Typography>
            </Stack>
          </Box>
        </CardContent>
      </Card>
    </Box>
  );
}
