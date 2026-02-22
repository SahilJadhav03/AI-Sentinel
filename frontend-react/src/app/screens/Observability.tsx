import { useState, useEffect } from 'react';
import {
  Box,
  Card,
  CardContent,
  Typography,
  Stack,
  Chip,
  Select,
  MenuItem,
  FormControl,
  InputLabel,
} from '@mui/material';
import { Grid } from '@mui/material';
import { TrendingUp, Speed, Error as ErrorIcon, CheckCircle } from '@mui/icons-material';
import { motion } from 'motion/react';
import {
  LineChart,
  Line,
  AreaChart,
  Area,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  Legend,
} from 'recharts';

const requestVolumeData = [
  { time: '00:00', requests: 1240, errors: 12 },
  { time: '02:00', requests: 890, errors: 8 },
  { time: '04:00', requests: 650, errors: 5 },
  { time: '06:00', requests: 1120, errors: 15 },
  { time: '08:00', requests: 2890, errors: 45 },
  { time: '10:00', requests: 4230, errors: 67 },
  { time: '12:00', requests: 5120, errors: 89 },
  { time: '14:00', requests: 4890, errors: 72 },
  { time: '16:00', requests: 3450, errors: 54 },
  { time: '18:00', requests: 2340, errors: 32 },
  { time: '20:00', requests: 1680, errors: 18 },
  { time: '22:00', requests: 1230, errors: 14 },
];

const latencyData = [
  { time: '00:00', p50: 120, p95: 245, p99: 380 },
  { time: '02:00', p50: 115, p95: 235, p99: 360 },
  { time: '04:00', p50: 108, p95: 220, p99: 340 },
  { time: '06:00', p50: 125, p95: 260, p99: 420 },
  { time: '08:00', p50: 145, p95: 310, p99: 520 },
  { time: '10:00', p50: 165, p95: 340, p99: 580 },
  { time: '12:00', p50: 178, p95: 365, p99: 620 },
  { time: '14:00', p50: 162, p95: 335, p99: 560 },
  { time: '16:00', p50: 148, p95: 295, p99: 480 },
  { time: '18:00', p50: 132, p95: 270, p99: 430 },
  { time: '20:00', p50: 125, p95: 255, p99: 395 },
  { time: '22:00', p50: 118, p95: 242, p99: 375 },
];

const providerLatency = [
  { provider: 'OpenAI', latency: 245 },
  { provider: 'Anthropic', latency: 189 },
  { provider: 'Together', latency: 312 },
  { provider: 'Ollama', latency: 156 },
];

export default function Observability() {
  const [timeRange, setTimeRange] = useState('24h');
  const [currentLatency, setCurrentLatency] = useState(245);
  const [requestRate, setRequestRate] = useState(4890);

  useEffect(() => {
    const interval = setInterval(() => {
      setCurrentLatency(prev => Math.max(150, Math.min(400, prev + (Math.random() - 0.5) * 30)));
      setRequestRate(prev => Math.max(3000, Math.min(6000, prev + (Math.random() - 0.5) * 200)));
    }, 2000);

    return () => clearInterval(interval);
  }, []);

  return (
    <Box>
      <Box sx={{ mb: 4 }}>
        <Stack direction="row" justifyContent="space-between" alignItems="flex-start">
          <Box>
            <Typography variant="h3" sx={{ fontWeight: 600, mb: 1 }}>
              Observability
            </Typography>
            <Typography variant="body1" color="text.secondary">
              Real-time metrics and performance monitoring
            </Typography>
          </Box>
          <FormControl sx={{ minWidth: 150 }}>
            <InputLabel>Time Range</InputLabel>
            <Select
              value={timeRange}
              label="Time Range"
              onChange={(e) => setTimeRange(e.target.value)}
              size="small"
            >
              <MenuItem value="1h">Last Hour</MenuItem>
              <MenuItem value="24h">Last 24 Hours</MenuItem>
              <MenuItem value="7d">Last 7 Days</MenuItem>
              <MenuItem value="30d">Last 30 Days</MenuItem>
            </Select>
          </FormControl>
        </Stack>
      </Box>

      {/* Real-time Metrics */}
      <Grid container spacing={3} sx={{ mb: 3 }}>
        <Grid size={{ xs: 12, sm: 6, lg: 3 }}>
          <motion.div
            initial={{ opacity: 0, scale: 0.9 }}
            animate={{ opacity: 1, scale: 1 }}
            transition={{ duration: 0.3 }}
          >
            <Card>
              <CardContent>
                <Stack direction="row" justifyContent="space-between" alignItems="flex-start">
                  <Box>
                    <Typography variant="body2" color="text.secondary" gutterBottom>
                      Request Rate
                    </Typography>
                    <motion.div
                      key={requestRate}
                      initial={{ scale: 1.2, opacity: 0 }}
                      animate={{ scale: 1, opacity: 1 }}
                      transition={{ duration: 0.3 }}
                    >
                      <Typography variant="h4" sx={{ fontWeight: 600 }}>
                        {requestRate.toLocaleString()}
                      </Typography>
                    </motion.div>
                    <Typography variant="caption" color="text.secondary">
                      requests/hour
                    </Typography>
                  </Box>
                  <Box
                    sx={{
                      width: 56,
                      height: 56,
                      borderRadius: '12px',
                      background: '#6750A420',
                      display: 'flex',
                      alignItems: 'center',
                      justifyContent: 'center',
                      color: '#6750A4',
                    }}
                  >
                    <TrendingUp sx={{ fontSize: 28 }} />
                  </Box>
                </Stack>
              </CardContent>
            </Card>
          </motion.div>
        </Grid>

        <Grid size={{ xs: 12, sm: 6, lg: 3 }}>
          <motion.div
            initial={{ opacity: 0, scale: 0.9 }}
            animate={{ opacity: 1, scale: 1 }}
            transition={{ duration: 0.3, delay: 0.1 }}
          >
            <Card>
              <CardContent>
                <Stack direction="row" justifyContent="space-between" alignItems="flex-start">
                  <Box>
                    <Typography variant="body2" color="text.secondary" gutterBottom>
                      p95 Latency
                    </Typography>
                    <motion.div
                      key={currentLatency}
                      initial={{ scale: 1.2, opacity: 0 }}
                      animate={{ scale: 1, opacity: 1 }}
                      transition={{ duration: 0.3 }}
                    >
                      <Typography variant="h4" sx={{ fontWeight: 600 }}>
                        {currentLatency.toFixed(0)}ms
                      </Typography>
                    </motion.div>
                    <motion.div
                      animate={{
                        scale: currentLatency > 300 ? [1, 1.1, 1] : 1,
                      }}
                      transition={{
                        duration: 1,
                        repeat: currentLatency > 300 ? Infinity : 0,
                      }}
                    >
                      <Chip
                        label={currentLatency > 300 ? 'High' : 'Normal'}
                        size="small"
                        color={currentLatency > 300 ? 'warning' : 'success'}
                        sx={{ mt: 0.5 }}
                      />
                    </motion.div>
                  </Box>
                  <Box
                    sx={{
                      width: 56,
                      height: 56,
                      borderRadius: '12px',
                      background: currentLatency > 300 ? '#F9A82520' : '#2E7D3220',
                      display: 'flex',
                      alignItems: 'center',
                      justifyContent: 'center',
                      color: currentLatency > 300 ? '#F9A825' : '#2E7D32',
                    }}
                  >
                    <Speed sx={{ fontSize: 28 }} />
                  </Box>
                </Stack>
              </CardContent>
            </Card>
          </motion.div>
        </Grid>

        <Grid size={{ xs: 12, sm: 6, lg: 3 }}>
          <motion.div
            initial={{ opacity: 0, scale: 0.9 }}
            animate={{ opacity: 1, scale: 1 }}
            transition={{ duration: 0.3, delay: 0.2 }}
          >
            <Card>
              <CardContent>
                <Stack direction="row" justifyContent="space-between" alignItems="flex-start">
                  <Box>
                    <Typography variant="body2" color="text.secondary" gutterBottom>
                      Error Rate
                    </Typography>
                    <Typography variant="h4" sx={{ fontWeight: 600 }}>
                      1.47%
                    </Typography>
                    <Chip label="Within SLA" size="small" color="success" sx={{ mt: 0.5 }} />
                  </Box>
                  <Box
                    sx={{
                      width: 56,
                      height: 56,
                      borderRadius: '12px',
                      background: '#B3261E20',
                      display: 'flex',
                      alignItems: 'center',
                      justifyContent: 'center',
                      color: '#B3261E',
                    }}
                  >
                    <ErrorIcon sx={{ fontSize: 28 }} />
                  </Box>
                </Stack>
              </CardContent>
            </Card>
          </motion.div>
        </Grid>

        <Grid size={{ xs: 12, sm: 6, lg: 3 }}>
          <motion.div
            initial={{ opacity: 0, scale: 0.9 }}
            animate={{ opacity: 1, scale: 1 }}
            transition={{ duration: 0.3, delay: 0.3 }}
          >
            <Card>
              <CardContent>
                <Stack direction="row" justifyContent="space-between" alignItems="flex-start">
                  <Box>
                    <Typography variant="body2" color="text.secondary" gutterBottom>
                      Success Rate
                    </Typography>
                    <Typography variant="h4" sx={{ fontWeight: 600 }}>
                      98.53%
                    </Typography>
                    <Chip label="Healthy" size="small" color="success" sx={{ mt: 0.5 }} />
                  </Box>
                  <Box
                    sx={{
                      width: 56,
                      height: 56,
                      borderRadius: '12px',
                      background: '#2E7D3220',
                      display: 'flex',
                      alignItems: 'center',
                      justifyContent: 'center',
                      color: '#2E7D32',
                    }}
                  >
                    <CheckCircle sx={{ fontSize: 28 }} />
                  </Box>
                </Stack>
              </CardContent>
            </Card>
          </motion.div>
        </Grid>
      </Grid>

      {/* Charts */}
      <Grid container spacing={3}>
        {/* Request Volume */}
        <Grid size={{ xs: 12, lg: 8 }}>
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.4 }}
          >
            <Card>
              <CardContent>
                <Typography variant="subtitle1" sx={{ mb: 3 }}>
                  API Request Volume & Errors
                </Typography>
                <ResponsiveContainer width="100%" height={300}>
                  <AreaChart data={requestVolumeData}>
                    <defs>
                      <linearGradient id="colorRequests" x1="0" y1="0" x2="0" y2="1">
                        <stop offset="5%" stopColor="#6750A4" stopOpacity={0.3} />
                        <stop offset="95%" stopColor="#6750A4" stopOpacity={0} />
                      </linearGradient>
                      <linearGradient id="colorErrors" x1="0" y1="0" x2="0" y2="1">
                        <stop offset="5%" stopColor="#B3261E" stopOpacity={0.3} />
                        <stop offset="95%" stopColor="#B3261E" stopOpacity={0} />
                      </linearGradient>
                    </defs>
                    <CartesianGrid strokeDasharray="3 3" opacity={0.3} />
                    <XAxis dataKey="time" />
                    <YAxis />
                    <Tooltip />
                    <Legend />
                    <Area
                      type="monotone"
                      dataKey="requests"
                      stroke="#6750A4"
                      strokeWidth={2}
                      fillOpacity={1}
                      fill="url(#colorRequests)"
                    />
                    <Area
                      type="monotone"
                      dataKey="errors"
                      stroke="#B3261E"
                      strokeWidth={2}
                      fillOpacity={1}
                      fill="url(#colorErrors)"
                    />
                  </AreaChart>
                </ResponsiveContainer>
              </CardContent>
            </Card>
          </motion.div>
        </Grid>

        {/* Provider Latency */}
        <Grid size={{ xs: 12, lg: 4 }}>
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.4, delay: 0.1 }}
          >
            <Card sx={{ height: '100%' }}>
              <CardContent>
                <Typography variant="subtitle1" sx={{ mb: 3 }}>
                  Provider Latency
                </Typography>
                <ResponsiveContainer width="100%" height={250}>
                  <BarChart data={providerLatency} layout="vertical">
                    <CartesianGrid strokeDasharray="3 3" opacity={0.3} />
                    <XAxis type="number" />
                    <YAxis dataKey="provider" type="category" width={80} />
                    <Tooltip />
                    <Bar dataKey="latency" fill="#6750A4" radius={[0, 8, 8, 0]} />
                  </BarChart>
                </ResponsiveContainer>
              </CardContent>
            </Card>
          </motion.div>
        </Grid>

        {/* Latency Percentiles */}
        <Grid size={{ xs: 12 }}>
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.4, delay: 0.2 }}
          >
            <Card>
              <CardContent>
                <Typography variant="subtitle1" sx={{ mb: 3 }}>
                  Latency Percentiles (24h)
                </Typography>
                <ResponsiveContainer width="100%" height={300}>
                  <LineChart data={latencyData}>
                    <CartesianGrid strokeDasharray="3 3" opacity={0.3} />
                    <XAxis dataKey="time" />
                    <YAxis />
                    <Tooltip />
                    <Legend />
                    <Line
                      type="monotone"
                      dataKey="p50"
                      stroke="#2E7D32"
                      strokeWidth={2}
                      dot={false}
                    />
                    <Line
                      type="monotone"
                      dataKey="p95"
                      stroke="#F9A825"
                      strokeWidth={2}
                      dot={false}
                    />
                    <Line
                      type="monotone"
                      dataKey="p99"
                      stroke="#B3261E"
                      strokeWidth={2}
                      dot={false}
                    />
                  </LineChart>
                </ResponsiveContainer>
              </CardContent>
            </Card>
          </motion.div>
        </Grid>
      </Grid>
    </Box>
  );
}
