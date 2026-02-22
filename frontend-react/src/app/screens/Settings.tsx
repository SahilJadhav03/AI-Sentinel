import { useState } from 'react';
import {
  Box,
  Card,
  CardContent,
  Typography,
  Button,
  Stack,
  TextField,
  IconButton,
  Chip,
  Divider,
  LinearProgress,
  Snackbar,
  Alert,
  InputAdornment,
  Tooltip,
} from '@mui/material';
import {
  Add,
  ContentCopy,
  Visibility,
  VisibilityOff,
  Delete,
  Check,
  Refresh,
  VpnKey,
} from '@mui/icons-material';
import { motion, AnimatePresence } from 'motion/react';
import {
  LineChart,
  Line,
  AreaChart,
  Area,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip as RechartsTooltip,
  ResponsiveContainer,
} from 'recharts';

interface APIKey {
  id: string;
  name: string;
  key: string;
  created: string;
  lastUsed: string;
  usage: number;
  limit: number;
  status: 'active' | 'expired';
}

const mockKeys: APIKey[] = [
  {
    id: '1',
    name: 'Production API',
    key: 'api_prod_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx',
    created: '2026-01-15',
    lastUsed: '2026-02-05 14:30',
    usage: 12847,
    limit: 50000,
    status: 'active',
  },
  {
    id: '2',
    name: 'Development API',
    key: 'api_dev_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx',
    created: '2026-01-20',
    lastUsed: '2026-02-05 12:15',
    usage: 3245,
    limit: 10000,
    status: 'active',
  },
  {
    id: '3',
    name: 'Legacy API',
    key: 'api_legacy_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx',
    created: '2025-12-01',
    lastUsed: '2026-01-28 09:42',
    usage: 9876,
    limit: 10000,
    status: 'expired',
  },
];

const usageData = [
  { date: 'Feb 1', usage: 8234 },
  { date: 'Feb 2', usage: 9456 },
  { date: 'Feb 3', usage: 11234 },
  { date: 'Feb 4', usage: 10987 },
  { date: 'Feb 5', usage: 12847 },
];

export default function Settings() {
  const [apiKeys, setApiKeys] = useState(mockKeys);
  const [showKeys, setShowKeys] = useState<{ [key: string]: boolean }>({});
  const [copiedKey, setCopiedKey] = useState<string | null>(null);
  const [showSuccess, setShowSuccess] = useState(false);

  const toggleKeyVisibility = (id: string) => {
    setShowKeys((prev) => ({ ...prev, [id]: !prev[id] }));
  };

  const handleCopyKey = (key: string, id: string) => {
    navigator.clipboard.writeText(key);
    setCopiedKey(id);
    setTimeout(() => setCopiedKey(null), 2000);
  };

  const handleRotateKey = () => {
    setShowSuccess(true);
    setTimeout(() => setShowSuccess(false), 3000);
  };

  const maskKey = (key: string) => {
    return key.substring(0, 8) + '•'.repeat(32) + key.substring(key.length - 4);
  };

  return (
    <Box>
      <Box sx={{ mb: 4 }}>
        <Typography variant="h3" sx={{ fontWeight: 600, mb: 1 }}>
          Settings
        </Typography>
        <Typography variant="body1" color="text.secondary">
          API key management and configuration
        </Typography>
      </Box>

      <Stack spacing={3}>
        {/* Token Usage Overview */}
        <Card>
          <CardContent>
            <Typography variant="subtitle1" sx={{ mb: 3 }}>
              Token Usage Overview
            </Typography>
            <ResponsiveContainer width="100%" height={250}>
              <AreaChart data={usageData}>
                <defs>
                  <linearGradient id="colorUsage" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor="#6750A4" stopOpacity={0.3} />
                    <stop offset="95%" stopColor="#6750A4" stopOpacity={0} />
                  </linearGradient>
                </defs>
                <CartesianGrid strokeDasharray="3 3" opacity={0.3} />
                <XAxis dataKey="date" />
                <YAxis />
                <RechartsTooltip />
                <Area
                  type="monotone"
                  dataKey="usage"
                  stroke="#6750A4"
                  strokeWidth={2}
                  fillOpacity={1}
                  fill="url(#colorUsage)"
                />
              </AreaChart>
            </ResponsiveContainer>
          </CardContent>
        </Card>

        {/* API Keys */}
        <Card>
          <CardContent>
            <Stack
              direction="row"
              justifyContent="space-between"
              alignItems="center"
              sx={{ mb: 3 }}
            >
              <Typography variant="subtitle1">API Keys</Typography>
              <Button variant="contained" startIcon={<Add />}>
                Generate New Key
              </Button>
            </Stack>

            <Stack spacing={2}>
              <AnimatePresence mode="popLayout">
                {apiKeys.map((apiKey, index) => (
                  <motion.div
                    key={apiKey.id}
                    initial={{ opacity: 0, y: 20 }}
                    animate={{ opacity: 1, y: 0 }}
                    exit={{ opacity: 0, x: -100 }}
                    transition={{ duration: 0.3, delay: index * 0.1 }}
                  >
                    <Card
                      variant="outlined"
                      sx={{
                        border: 2,
                        borderColor:
                          apiKey.status === 'expired' ? 'error.main' : 'divider',
                      }}
                    >
                      <CardContent>
                        <Stack spacing={2}>
                          {/* Header */}
                          <Stack
                            direction="row"
                            justifyContent="space-between"
                            alignItems="flex-start"
                          >
                            <Box>
                              <Stack direction="row" spacing={1} alignItems="center">
                                <Typography variant="subtitle2">
                                  {apiKey.name}
                                </Typography>
                                <Chip
                                  label={apiKey.status}
                                  size="small"
                                  color={
                                    apiKey.status === 'active' ? 'success' : 'error'
                                  }
                                  sx={{ textTransform: 'capitalize' }}
                                />
                              </Stack>
                              <Typography variant="caption" color="text.secondary">
                                Created: {apiKey.created} • Last used: {apiKey.lastUsed}
                              </Typography>
                            </Box>
                            <Stack direction="row" spacing={1}>
                              <Tooltip title="Rotate key">
                                <IconButton size="small" onClick={handleRotateKey}>
                                  <Refresh />
                                </IconButton>
                              </Tooltip>
                              <Tooltip title="Delete key">
                                <IconButton size="small" color="error">
                                  <Delete />
                                </IconButton>
                              </Tooltip>
                            </Stack>
                          </Stack>

                          <Divider />

                          {/* API Key */}
                          <Box>
                            <TextField
                              fullWidth
                              value={
                                showKeys[apiKey.id] ? apiKey.key : maskKey(apiKey.key)
                              }
                              size="small"
                              InputProps={{
                                readOnly: true,
                                sx: { fontFamily: 'monospace', fontSize: '13px' },
                                endAdornment: (
                                  <InputAdornment position="end">
                                    <IconButton
                                      onClick={() => toggleKeyVisibility(apiKey.id)}
                                      size="small"
                                    >
                                      {showKeys[apiKey.id] ? (
                                        <VisibilityOff />
                                      ) : (
                                        <Visibility />
                                      )}
                                    </IconButton>
                                    <motion.div
                                      whileTap={{ scale: 0.9 }}
                                      animate={
                                        copiedKey === apiKey.id
                                          ? { scale: [1, 1.2, 1] }
                                          : {}
                                      }
                                    >
                                      <IconButton
                                        onClick={() =>
                                          handleCopyKey(apiKey.key, apiKey.id)
                                        }
                                        size="small"
                                        color={
                                          copiedKey === apiKey.id
                                            ? 'success'
                                            : 'default'
                                        }
                                      >
                                        {copiedKey === apiKey.id ? (
                                          <Check />
                                        ) : (
                                          <ContentCopy />
                                        )}
                                      </IconButton>
                                    </motion.div>
                                  </InputAdornment>
                                ),
                              }}
                            />
                          </Box>

                          {/* Usage Stats */}
                          <Box>
                            <Stack
                              direction="row"
                              justifyContent="space-between"
                              sx={{ mb: 0.5 }}
                            >
                              <Typography variant="caption" color="text.secondary">
                                Usage
                              </Typography>
                              <Typography variant="caption" color="text.secondary">
                                {apiKey.usage.toLocaleString()} /{' '}
                                {apiKey.limit.toLocaleString()}
                              </Typography>
                            </Stack>
                            <LinearProgress
                              variant="determinate"
                              value={(apiKey.usage / apiKey.limit) * 100}
                              sx={{
                                height: 8,
                                borderRadius: 4,
                                backgroundColor: (theme) =>
                                  `${theme.palette.primary.main}20`,
                              }}
                            />
                            <Typography
                              variant="caption"
                              color="text.secondary"
                              sx={{ mt: 0.5 }}
                            >
                              {(
                                ((apiKey.limit - apiKey.usage) / apiKey.limit) *
                                100
                              ).toFixed(1)}
                              % remaining
                            </Typography>
                          </Box>
                        </Stack>
                      </CardContent>
                    </Card>
                  </motion.div>
                ))}
              </AnimatePresence>
            </Stack>
          </CardContent>
        </Card>

        {/* Security Best Practices */}
        <Card sx={{ bgcolor: 'info.main', color: 'white' }}>
          <CardContent>
            <Stack direction="row" spacing={2} alignItems="flex-start">
              <VpnKey sx={{ fontSize: 28 }} />
              <Box>
                <Typography variant="subtitle2" sx={{ mb: 1 }}>
                  API Key Security Best Practices
                </Typography>
                <Stack spacing={0.5} component="ul" sx={{ pl: 2, m: 0 }}>
                  <Typography variant="caption" component="li">
                    Never commit API keys to version control
                  </Typography>
                  <Typography variant="caption" component="li">
                    Rotate keys regularly (recommended: every 90 days)
                  </Typography>
                  <Typography variant="caption" component="li">
                    Use different keys for development and production
                  </Typography>
                  <Typography variant="caption" component="li">
                    Monitor usage patterns for anomalies
                  </Typography>
                  <Typography variant="caption" component="li">
                    Immediately revoke compromised keys
                  </Typography>
                </Stack>
              </Box>
            </Stack>
          </CardContent>
        </Card>
      </Stack>

      {/* Success Snackbar */}
      <Snackbar
        open={showSuccess}
        autoHideDuration={3000}
        onClose={() => setShowSuccess(false)}
        anchorOrigin={{ vertical: 'bottom', horizontal: 'right' }}
      >
        <Alert
          onClose={() => setShowSuccess(false)}
          severity="success"
          icon={<Check />}
          sx={{ boxShadow: 3 }}
        >
          API key rotated successfully! New key has been generated.
        </Alert>
      </Snackbar>
    </Box>
  );
}
