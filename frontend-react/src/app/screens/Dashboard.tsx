import { useState, useEffect } from 'react';
import {
  Box,
  Card,
  CardContent,
  Typography,
  Chip,
  Stack,
  LinearProgress,
  Alert,
  Snackbar,
} from '@mui/material';
import { Grid } from '@mui/material';
import {
  TrendingUp,
  Warning,
  CheckCircle,
  Block,
  Speed,
  Storage,
  CloudQueue,
  Security,
} from '@mui/icons-material';
import { motion } from 'motion/react';
import {
  AreaChart,
  Area,
  BarChart,
  Bar,
  PieChart,
  Pie,
  Cell,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  Legend,
} from 'recharts';

const requestData = [
  { time: '00:00', requests: 1200, blocked: 45 },
  { time: '04:00', requests: 800, blocked: 20 },
  { time: '08:00', requests: 2400, blocked: 120 },
  { time: '12:00', requests: 3200, blocked: 180 },
  { time: '16:00', requests: 2800, blocked: 95 },
  { time: '20:00', requests: 1600, blocked: 55 },
];

const providerData = [
  { name: 'OpenAI', value: 45, color: '#10a37f' },
  { name: 'Anthropic', value: 30, color: '#d97757' },
  { name: 'Together', value: 15, color: '#7c3aed' },
  { name: 'Ollama', value: 10, color: '#3b82f6' },
];

const riskData = [
  { severity: 'Critical', count: 12 },
  { severity: 'High', count: 34 },
  { severity: 'Medium', count: 67 },
  { severity: 'Low', count: 145 },
];

interface StatCardProps {
  title: string;
  value: string | number;
  change?: string;
  icon: React.ReactNode;
  color: string;
  trend?: 'up' | 'down';
}

function StatCard({ title, value, change, icon, color, trend }: StatCardProps) {
  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.3 }}
      whileHover={{ y: -4, transition: { duration: 0.2 } }}
    >
      <Card sx={{ height: '100%' }}>
        <CardContent>
          <Stack direction="row" justifyContent="space-between" alignItems="flex-start">
            <Box>
              <Typography variant="body2" color="text.secondary" gutterBottom>
                {title}
              </Typography>
              <Typography variant="h4" sx={{ fontWeight: 600, mb: 1 }}>
                {value}
              </Typography>
              {change && (
                <Chip
                  label={change}
                  size="small"
                  icon={trend === 'up' ? <TrendingUp /> : undefined}
                  color={trend === 'up' ? 'success' : 'default'}
                  sx={{ height: 24 }}
                />
              )}
            </Box>
            <Box
              sx={{
                width: 56,
                height: 56,
                borderRadius: '12px',
                background: `${color}20`,
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                color: color,
              }}
            >
              {icon}
            </Box>
          </Stack>
        </CardContent>
      </Card>
    </motion.div>
  );
}

export default function Dashboard() {
  const [showAlert, setShowAlert] = useState(false);
  const [latency, setLatency] = useState(245);

  useEffect(() => {
    const timer = setTimeout(() => setShowAlert(true), 2000);

    // Simulate real-time latency updates
    const latencyInterval = setInterval(() => {
      setLatency(prev => Math.max(150, Math.min(400, prev + (Math.random() - 0.5) * 50)));
    }, 3000);

    return () => {
      clearTimeout(timer);
      clearInterval(latencyInterval);
    };
  }, []);

  return (
    <Box>
      <Box sx={{ mb: 4 }}>
        <Typography variant="h3" sx={{ fontWeight: 600, mb: 1 }}>
          Dashboard
        </Typography>
        <Typography variant="body1" color="text.secondary">
          Real-time monitoring and security insights
        </Typography>
      </Box>

      <Grid container spacing={3}>
        {/* Stat Cards */}
        <Grid size={{ xs: 12, sm: 6, lg: 3 }}>
          <StatCard
            title="Total Requests"
            value="12,847"
            change="+12.5%"
            icon={<CloudQueue sx={{ fontSize: 28 }} />}
            color="#6750A4"
            trend="up"
          />
        </Grid>
        <Grid size={{ xs: 12, sm: 6, lg: 3 }}>
          <StatCard
            title="Blocked Prompts"
            value="515"
            change="+8.2%"
            icon={<Block sx={{ fontSize: 28 }} />}
            color="#B3261E"
            trend="up"
          />
        </Grid>
        <Grid size={{ xs: 12, sm: 6, lg: 3 }}>
          <StatCard
            title="Active Policies"
            value="24"
            icon={<Security sx={{ fontSize: 28 }} />}
            color="#2E7D32"
          />
        </Grid>
        <Grid size={{ xs: 12, sm: 6, lg: 3 }}>
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.3 }}
          >
            <Card>
              <CardContent>
                <Stack direction="row" justifyContent="space-between" alignItems="flex-start">
                  <Box sx={{ width: '100%' }}>
                    <Typography variant="body2" color="text.secondary" gutterBottom>
                      Avg Latency (p95)
                    </Typography>
                    <Typography variant="h4" sx={{ fontWeight: 600, mb: 1 }}>
                      {latency.toFixed(0)}ms
                    </Typography>
                    <motion.div
                      animate={{
                        scale: [1, 1.02, 1],
                      }}
                      transition={{
                        duration: 2,
                        repeat: Infinity,
                        ease: 'easeInOut',
                      }}
                    >
                      <LinearProgress
                        variant="determinate"
                        value={Math.min(100, (latency / 400) * 100)}
                        sx={{
                          height: 8,
                          borderRadius: 4,
                          backgroundColor: (theme) => `${theme.palette.primary.main}20`,
                        }}
                      />
                    </motion.div>
                  </Box>
                  <Box
                    sx={{
                      width: 56,
                      height: 56,
                      borderRadius: '12px',
                      background: '#F9A82520',
                      display: 'flex',
                      alignItems: 'center',
                      justifyContent: 'center',
                      color: '#F9A825',
                      ml: 2,
                    }}
                  >
                    <Speed sx={{ fontSize: 28 }} />
                  </Box>
                </Stack>
              </CardContent>
            </Card>
          </motion.div>
        </Grid>

        {/* Request Volume Chart */}
        <Grid size={{ xs: 12, lg: 8 }}>
          <motion.div
            initial={{ opacity: 0, scale: 0.95 }}
            animate={{ opacity: 1, scale: 1 }}
            transition={{ duration: 0.4, delay: 0.1 }}
          >
            <Card>
              <CardContent>
                <Typography variant="subtitle1" sx={{ mb: 3 }}>
                  Request Volume (24h)
                </Typography>
                <ResponsiveContainer width="100%" height={300}>
                  <AreaChart data={requestData}>
                    <defs>
                      <linearGradient id="colorRequests" x1="0" y1="0" x2="0" y2="1">
                        <stop offset="5%" stopColor="#6750A4" stopOpacity={0.3} />
                        <stop offset="95%" stopColor="#6750A4" stopOpacity={0} />
                      </linearGradient>
                      <linearGradient id="colorBlocked" x1="0" y1="0" x2="0" y2="1">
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
                      dataKey="blocked"
                      stroke="#B3261E"
                      strokeWidth={2}
                      fillOpacity={1}
                      fill="url(#colorBlocked)"
                    />
                  </AreaChart>
                </ResponsiveContainer>
              </CardContent>
            </Card>
          </motion.div>
        </Grid>

        {/* Provider Distribution */}
        <Grid size={{ xs: 12, lg: 4 }}>
          <motion.div
            initial={{ opacity: 0, scale: 0.95 }}
            animate={{ opacity: 1, scale: 1 }}
            transition={{ duration: 0.4, delay: 0.2 }}
          >
            <Card sx={{ height: '100%' }}>
              <CardContent>
                <Typography variant="subtitle1" sx={{ mb: 3 }}>
                  LLM Provider Usage
                </Typography>
                <ResponsiveContainer width="100%" height={250}>
                  <PieChart>
                    <Pie
                      data={providerData}
                      cx="50%"
                      cy="50%"
                      innerRadius={60}
                      outerRadius={90}
                      paddingAngle={2}
                      dataKey="value"
                    >
                      {providerData.map((entry, index) => (
                        <Cell key={`cell-${index}`} fill={entry.color} />
                      ))}
                    </Pie>
                    <Tooltip />
                  </PieChart>
                </ResponsiveContainer>
                <Stack spacing={1} sx={{ mt: 2 }}>
                  {providerData.map((provider) => (
                    <Stack key={provider.name} direction="row" justifyContent="space-between" alignItems="center">
                      <Stack direction="row" spacing={1} alignItems="center">
                        <Box sx={{ width: 12, height: 12, borderRadius: '3px', bgcolor: provider.color }} />
                        <Typography variant="body2">{provider.name}</Typography>
                      </Stack>
                      <Typography variant="body2" sx={{ fontWeight: 600 }}>
                        {provider.value}%
                      </Typography>
                    </Stack>
                  ))}
                </Stack>
              </CardContent>
            </Card>
          </motion.div>
        </Grid>

        {/* Risk Distribution */}
        <Grid size={{ xs: 12 }}>
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.4, delay: 0.3 }}
          >
            <Card>
              <CardContent>
                <Typography variant="subtitle1" sx={{ mb: 3 }}>
                  Flagged Prompts by Severity
                </Typography>
                <ResponsiveContainer width="100%" height={250}>
                  <BarChart data={riskData}>
                    <CartesianGrid strokeDasharray="3 3" opacity={0.3} />
                    <XAxis dataKey="severity" />
                    <YAxis />
                    <Tooltip />
                    <Bar dataKey="count" radius={[8, 8, 0, 0]}>
                      {riskData.map((entry, index) => (
                        <Cell
                          key={`cell-${index}`}
                          fill={
                            entry.severity === 'Critical'
                              ? '#B3261E'
                              : entry.severity === 'High'
                                ? '#F9A825'
                                : entry.severity === 'Medium'
                                  ? '#2E7D32'
                                  : '#6750A4'
                          }
                        />
                      ))}
                    </Bar>
                  </BarChart>
                </ResponsiveContainer>
              </CardContent>
            </Card>
          </motion.div>
        </Grid>
      </Grid>

      {/* Alert Snackbar */}
      <Snackbar
        open={showAlert}
        autoHideDuration={6000}
        onClose={() => setShowAlert(false)}
        anchorOrigin={{ vertical: 'bottom', horizontal: 'right' }}
      >
        <Alert
          onClose={() => setShowAlert(false)}
          severity="warning"
          icon={<Warning />}
          sx={{ boxShadow: 3 }}
        >
          3 high-risk prompts detected in the last 10 minutes
        </Alert>
      </Snackbar>
    </Box>
  );
}
