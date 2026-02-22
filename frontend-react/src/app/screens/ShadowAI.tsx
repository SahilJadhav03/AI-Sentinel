import { useState } from 'react';
import {
  Box,
  Card,
  CardContent,
  Typography,
  Stack,
  Chip,
  IconButton,
  Collapse,
  Table,
  TableBody,
  TableCell,
  TableRow,
} from '@mui/material';
import {
  Timeline,
  TimelineItem,
  TimelineSeparator,
  TimelineConnector,
  TimelineContent,
  TimelineDot,
  TimelineOppositeContent,
} from '@mui/lab';
import {
  Warning,
  CheckCircle,
  ExpandMore,
  ExpandLess,
  Language,
  Computer,
  Cloud,
} from '@mui/icons-material';
import { motion } from 'motion/react';

interface ShadowEvent {
  id: string;
  timestamp: string;
  type: 'unauthorized' | 'suspicious' | 'blocked';
  service: string;
  ip: string;
  hostname: string;
  details: string;
  requestCount: number;
}

const mockEvents: ShadowEvent[] = [
  {
    id: '1',
    timestamp: '2026-02-05 14:52:33',
    type: 'blocked',
    service: 'ChatGPT Web',
    ip: '192.168.1.45',
    hostname: 'laptop-dev-01.company.com',
    details: 'Unauthorized LLM API access detected via browser',
    requestCount: 12,
  },
  {
    id: '2',
    timestamp: '2026-02-05 14:35:18',
    type: 'suspicious',
    service: 'Claude API',
    ip: '10.0.2.134',
    hostname: 'workstation-marketing.company.com',
    details: 'Unusual API key detected in network traffic',
    requestCount: 5,
  },
  {
    id: '3',
    timestamp: '2026-02-05 13:48:22',
    type: 'unauthorized',
    service: 'Bard',
    ip: '192.168.1.78',
    hostname: 'desktop-sales-03.company.com',
    details: 'Direct access to Google Bard outside corporate gateway',
    requestCount: 8,
  },
  {
    id: '4',
    timestamp: '2026-02-05 12:15:07',
    type: 'blocked',
    service: 'HuggingFace API',
    ip: '10.0.3.56',
    hostname: 'ml-server-02.company.com',
    details: 'Unapproved model endpoint access attempt',
    requestCount: 23,
  },
];

export default function ShadowAI() {
  const [expandedEvent, setExpandedEvent] = useState<string | null>(null);

  const getEventColor = (type: string) => {
    switch (type) {
      case 'blocked':
        return '#B3261E';
      case 'suspicious':
        return '#F9A825';
      case 'unauthorized':
        return '#FB8C00';
      default:
        return '#6750A4';
    }
  };

  const getEventIcon = (type: string) => {
    switch (type) {
      case 'blocked':
        return <Warning />;
      case 'suspicious':
        return <Warning />;
      case 'unauthorized':
        return <Cloud />;
      default:
        return <CheckCircle />;
    }
  };

  return (
    <Box>
      <Box sx={{ mb: 4 }}>
        <Typography variant="h3" sx={{ fontWeight: 600, mb: 1 }}>
          Shadow AI Detection
        </Typography>
        <Typography variant="body1" color="text.secondary">
          Monitor unauthorized LLM usage and suspicious outbound traffic
        </Typography>
      </Box>

      <Stack direction={{ xs: 'column', lg: 'row' }} spacing={3} sx={{ mb: 3 }}>
        <Card sx={{ flex: 1 }}>
          <CardContent>
            <Stack direction="row" justifyContent="space-between" alignItems="center">
              <Box>
                <Typography variant="body2" color="text.secondary" gutterBottom>
                  Blocked Today
                </Typography>
                <Typography variant="h4" sx={{ fontWeight: 600 }}>
                  34
                </Typography>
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
                <Warning sx={{ fontSize: 28 }} />
              </Box>
            </Stack>
          </CardContent>
        </Card>

        <Card sx={{ flex: 1 }}>
          <CardContent>
            <Stack direction="row" justifyContent="space-between" alignItems="center">
              <Box>
                <Typography variant="body2" color="text.secondary" gutterBottom>
                  Suspicious Activity
                </Typography>
                <Typography variant="h4" sx={{ fontWeight: 600 }}>
                  12
                </Typography>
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
                }}
              >
                <Language sx={{ fontSize: 28 }} />
              </Box>
            </Stack>
          </CardContent>
        </Card>

        <Card sx={{ flex: 1 }}>
          <CardContent>
            <Stack direction="row" justifyContent="space-between" alignItems="center">
              <Box>
                <Typography variant="body2" color="text.secondary" gutterBottom>
                  Unique Devices
                </Typography>
                <Typography variant="h4" sx={{ fontWeight: 600 }}>
                  8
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
                <Computer sx={{ fontSize: 28 }} />
              </Box>
            </Stack>
          </CardContent>
        </Card>
      </Stack>

      <Card>
        <CardContent>
          <Typography variant="subtitle1" sx={{ mb: 3 }}>
            Detection Timeline
          </Typography>

          <Timeline position="right">
            {mockEvents.map((event, index) => (
              <motion.div
                key={event.id}
                initial={{ opacity: 0, x: -50 }}
                animate={{ opacity: 1, x: 0 }}
                transition={{ duration: 0.3, delay: index * 0.1 }}
              >
                <TimelineItem>
                  <TimelineOppositeContent color="text.secondary" sx={{ flex: 0.3 }}>
                    <Typography variant="caption">{event.timestamp}</Typography>
                  </TimelineOppositeContent>
                  <TimelineSeparator>
                    <motion.div
                      animate={
                        event.type === 'blocked'
                          ? {
                            scale: [1, 1.2, 1],
                          }
                          : {}
                      }
                      transition={{
                        duration: 2,
                        repeat: event.type === 'blocked' ? Infinity : 0,
                      }}
                    >
                      <TimelineDot
                        sx={{
                          bgcolor: getEventColor(event.type),
                          boxShadow: `0 0 10px ${getEventColor(event.type)}60`,
                        }}
                      >
                        {getEventIcon(event.type)}
                      </TimelineDot>
                    </motion.div>
                    {index < mockEvents.length - 1 && <TimelineConnector />}
                  </TimelineSeparator>
                  <TimelineContent sx={{ flex: 1 }}>
                    <Card
                      sx={{
                        mb: 2,
                        border: 2,
                        borderColor:
                          expandedEvent === event.id
                            ? getEventColor(event.type)
                            : 'transparent',
                        transition: 'all 0.2s',
                        '&:hover': {
                          borderColor: `${getEventColor(event.type)}60`,
                        },
                      }}
                    >
                      <CardContent>
                        <Stack
                          direction="row"
                          justifyContent="space-between"
                          alignItems="flex-start"
                        >
                          <Box sx={{ flex: 1 }}>
                            <Stack direction="row" spacing={1} alignItems="center" sx={{ mb: 1 }}>
                              <Typography variant="subtitle2">{event.service}</Typography>
                              <Chip
                                label={event.type}
                                size="small"
                                sx={{
                                  bgcolor: `${getEventColor(event.type)}20`,
                                  color: getEventColor(event.type),
                                  fontWeight: 600,
                                  textTransform: 'capitalize',
                                }}
                              />
                              <Chip
                                label={`${event.requestCount} requests`}
                                size="small"
                                variant="outlined"
                              />
                            </Stack>
                            <Typography variant="body2" color="text.secondary">
                              {event.details}
                            </Typography>
                          </Box>
                          <IconButton
                            onClick={() =>
                              setExpandedEvent(expandedEvent === event.id ? null : event.id)
                            }
                          >
                            {expandedEvent === event.id ? <ExpandLess /> : <ExpandMore />}
                          </IconButton>
                        </Stack>

                        <Collapse in={expandedEvent === event.id}>
                          <Box sx={{ mt: 2, pt: 2, borderTop: 1, borderColor: 'divider' }}>
                            <Typography variant="subtitle2" sx={{ mb: 1.5 }}>
                              Connection Details
                            </Typography>
                            <Table size="small">
                              <TableBody>
                                <TableRow>
                                  <TableCell sx={{ fontWeight: 600, width: 120 }}>
                                    IP Address
                                  </TableCell>
                                  <TableCell>
                                    <Typography
                                      variant="caption"
                                      sx={{ fontFamily: 'monospace' }}
                                    >
                                      {event.ip}
                                    </Typography>
                                  </TableCell>
                                </TableRow>
                                <TableRow>
                                  <TableCell sx={{ fontWeight: 600 }}>Hostname</TableCell>
                                  <TableCell>
                                    <Typography
                                      variant="caption"
                                      sx={{ fontFamily: 'monospace' }}
                                    >
                                      {event.hostname}
                                    </Typography>
                                  </TableCell>
                                </TableRow>
                                <TableRow>
                                  <TableCell sx={{ fontWeight: 600 }}>Service</TableCell>
                                  <TableCell>{event.service}</TableCell>
                                </TableRow>
                                <TableRow>
                                  <TableCell sx={{ fontWeight: 600 }}>Requests</TableCell>
                                  <TableCell>{event.requestCount}</TableCell>
                                </TableRow>
                              </TableBody>
                            </Table>
                          </Box>
                        </Collapse>
                      </CardContent>
                    </Card>
                  </TimelineContent>
                </TimelineItem>
              </motion.div>
            ))}
          </Timeline>
        </CardContent>
      </Card>
    </Box>
  );
}
