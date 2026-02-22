import { useState } from 'react';
import {
  Box,
  Card,
  CardContent,
  Typography,
  Button,
  Stack,
  Chip,
  LinearProgress,
  IconButton,
  Menu,
  MenuItem,
  Avatar,
  AvatarGroup,
  Tooltip,
} from '@mui/material';
import { Grid } from '@mui/material';
import {
  Upload,
  InsertDriveFile,
  MoreVert,
  Visibility,
  Download,
  Delete,
  Lock,
  LockOpen,
  PictureAsPdf,
  TableChart,
  Description,
  Memory,
} from '@mui/icons-material';
import { motion } from 'motion/react';

interface Document {
  id: string;
  name: string;
  type: 'pdf' | 'csv' | 'txt';
  size: string;
  uploadedAt: string;
  status: 'indexed' | 'processing' | 'pending';
  chunks: number;
  accessLevel: 'public' | 'private' | 'restricted';
  tags: string[];
  sharedWith: string[];
}

const mockDocuments: Document[] = [
  {
    id: '1',
    name: 'Product Documentation Q4 2025.pdf',
    type: 'pdf',
    size: '2.4 MB',
    uploadedAt: '2026-02-05 10:30',
    status: 'indexed',
    chunks: 245,
    accessLevel: 'restricted',
    tags: ['product', 'documentation'],
    sharedWith: ['Engineering', 'Product'],
  },
  {
    id: '2',
    name: 'Customer_Data_Export.csv',
    type: 'csv',
    size: '5.8 MB',
    uploadedAt: '2026-02-04 15:22',
    status: 'indexed',
    chunks: 1024,
    accessLevel: 'private',
    tags: ['customer', 'data'],
    sharedWith: ['Data Team'],
  },
  {
    id: '3',
    name: 'Company Policies 2026.pdf',
    type: 'pdf',
    size: '1.2 MB',
    uploadedAt: '2026-02-03 09:15',
    status: 'indexed',
    chunks: 156,
    accessLevel: 'public',
    tags: ['policy', 'hr'],
    sharedWith: ['All Employees'],
  },
  {
    id: '4',
    name: 'security_guidelines.txt',
    type: 'txt',
    size: '124 KB',
    uploadedAt: '2026-02-05 14:20',
    status: 'processing',
    chunks: 0,
    accessLevel: 'restricted',
    tags: ['security'],
    sharedWith: ['Security Team'],
  },
];

export default function RAGVault() {
  const [anchorEl, setAnchorEl] = useState<null | HTMLElement>(null);
  const [selectedDoc, setSelectedDoc] = useState<string | null>(null);

  const handleMenuOpen = (event: React.MouseEvent<HTMLElement>, docId: string) => {
    setAnchorEl(event.currentTarget);
    setSelectedDoc(docId);
  };

  const handleMenuClose = () => {
    setAnchorEl(null);
    setSelectedDoc(null);
  };

  const getFileIcon = (type: string) => {
    switch (type) {
      case 'pdf':
        return <PictureAsPdf sx={{ fontSize: 40, color: '#B3261E' }} />;
      case 'csv':
        return <TableChart sx={{ fontSize: 40, color: '#2E7D32' }} />;
      case 'txt':
        return <Description sx={{ fontSize: 40, color: '#6750A4' }} />;
      default:
        return <InsertDriveFile sx={{ fontSize: 40 }} />;
    }
  };

  const getAccessIcon = (level: string) => {
    return level === 'public' ? <LockOpen /> : <Lock />;
  };

  return (
    <Box>
      <Box sx={{ mb: 4 }}>
        <Stack direction="row" justifyContent="space-between" alignItems="flex-start">
          <Box>
            <Typography variant="h3" sx={{ fontWeight: 600, mb: 1 }}>
              RAG Vault
            </Typography>
            <Typography variant="body1" color="text.secondary">
              Manage knowledge base and context documents
            </Typography>
          </Box>
          <Button variant="contained" size="large" startIcon={<Upload />}>
            Upload Document
          </Button>
        </Stack>
      </Box>

      {/* Stats */}
      <Grid container spacing={3} sx={{ mb: 3 }}>
        <Grid size={{ xs: 12, sm: 6, md: 3 }}>
          <Card>
            <CardContent>
              <Stack direction="row" justifyContent="space-between" alignItems="center">
                <Box>
                  <Typography variant="body2" color="text.secondary" gutterBottom>
                    Total Documents
                  </Typography>
                  <Typography variant="h4" sx={{ fontWeight: 600 }}>
                    {mockDocuments.length}
                  </Typography>
                </Box>
                <InsertDriveFile sx={{ fontSize: 40, color: '#6750A4' }} />
              </Stack>
            </CardContent>
          </Card>
        </Grid>
        <Grid size={{ xs: 12, sm: 6, md: 3 }}>
          <Card>
            <CardContent>
              <Stack direction="row" justifyContent="space-between" alignItems="center">
                <Box>
                  <Typography variant="body2" color="text.secondary" gutterBottom>
                    Total Chunks
                  </Typography>
                  <Typography variant="h4" sx={{ fontWeight: 600 }}>
                    1,425
                  </Typography>
                </Box>
                <Memory sx={{ fontSize: 40, color: '#2E7D32' }} />
              </Stack>
            </CardContent>
          </Card>
        </Grid>
        <Grid size={{ xs: 12, sm: 6, md: 3 }}>
          <Card>
            <CardContent>
              <Stack direction="row" justifyContent="space-between" alignItems="center">
                <Box>
                  <Typography variant="body2" color="text.secondary" gutterBottom>
                    Storage Used
                  </Typography>
                  <Typography variant="h4" sx={{ fontWeight: 600 }}>
                    9.5 MB
                  </Typography>
                </Box>
                <Box sx={{ width: 56, textAlign: 'center' }}>
                  <Typography variant="caption" color="text.secondary">
                    of 1 GB
                  </Typography>
                </Box>
              </Stack>
            </CardContent>
          </Card>
        </Grid>
        <Grid size={{ xs: 12, sm: 6, md: 3 }}>
          <Card>
            <CardContent>
              <Stack direction="row" justifyContent="space-between" alignItems="center">
                <Box>
                  <Typography variant="body2" color="text.secondary" gutterBottom>
                    Processing
                  </Typography>
                  <Typography variant="h4" sx={{ fontWeight: 600 }}>
                    1
                  </Typography>
                </Box>
                <motion.div
                  animate={{ rotate: 360 }}
                  transition={{ duration: 2, repeat: Infinity, ease: 'linear' }}
                >
                  <Memory sx={{ fontSize: 40, color: '#F9A825' }} />
                </motion.div>
              </Stack>
            </CardContent>
          </Card>
        </Grid>
      </Grid>

      {/* Documents Grid */}
      <Grid container spacing={3}>
        {mockDocuments.map((doc, index) => (
          <Grid key={doc.id} size={{ xs: 12, md: 6, lg: 4 }}>
            <motion.div
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.3, delay: index * 0.1 }}
              whileHover={{ y: -8, transition: { duration: 0.2 } }}
            >
              <Card
                sx={{
                  height: '100%',
                  position: 'relative',
                  border: 1,
                  borderColor: 'divider',
                  '&:hover': {
                    borderColor: 'primary.main',
                    boxShadow: 3,
                  },
                }}
              >
                <CardContent>
                  <Stack spacing={2}>
                    {/* Header */}
                    <Stack direction="row" justifyContent="space-between" alignItems="flex-start">
                      <Box sx={{ flex: 1 }}>
                        {getFileIcon(doc.type)}
                      </Box>
                      <IconButton
                        size="small"
                        onClick={(e) => handleMenuOpen(e, doc.id)}
                      >
                        <MoreVert />
                      </IconButton>
                    </Stack>

                    {/* File Info */}
                    <Box>
                      <Tooltip title={doc.name}>
                        <Typography
                          variant="subtitle2"
                          sx={{
                            mb: 0.5,
                            overflow: 'hidden',
                            textOverflow: 'ellipsis',
                            whiteSpace: 'nowrap',
                          }}
                        >
                          {doc.name}
                        </Typography>
                      </Tooltip>
                      <Typography variant="caption" color="text.secondary">
                        {doc.size} • {doc.uploadedAt}
                      </Typography>
                    </Box>

                    {/* Status */}
                    <Box>
                      {doc.status === 'processing' ? (
                        <Box>
                          <Stack
                            direction="row"
                            justifyContent="space-between"
                            sx={{ mb: 0.5 }}
                          >
                            <Typography variant="caption">Processing...</Typography>
                            <Typography variant="caption">65%</Typography>
                          </Stack>
                          <LinearProgress variant="determinate" value={65} />
                        </Box>
                      ) : (
                        <Chip
                          label={`${doc.chunks} chunks indexed`}
                          size="small"
                          color="success"
                          icon={<Memory />}
                          sx={{ borderRadius: '6px' }}
                        />
                      )}
                    </Box>

                    {/* Access Level */}
                    <Stack direction="row" spacing={1} alignItems="center">
                      {getAccessIcon(doc.accessLevel)}
                      <Typography variant="caption" sx={{ textTransform: 'capitalize' }}>
                        {doc.accessLevel}
                      </Typography>
                    </Stack>

                    {/* Tags */}
                    <Stack direction="row" spacing={1} flexWrap="wrap" gap={1}>
                      {doc.tags.map((tag) => (
                        <Chip
                          key={tag}
                          label={tag}
                          size="small"
                          variant="outlined"
                          sx={{ height: 24 }}
                        />
                      ))}
                    </Stack>

                    {/* Shared With */}
                    <Box>
                      <Typography variant="caption" color="text.secondary" sx={{ mb: 1 }}>
                        Shared with:
                      </Typography>
                      <AvatarGroup max={3} sx={{ justifyContent: 'flex-start' }}>
                        {doc.sharedWith.map((group) => (
                          <Avatar
                            key={group}
                            sx={{
                              width: 32,
                              height: 32,
                              fontSize: '0.75rem',
                              bgcolor: 'primary.main',
                            }}
                          >
                            {group.charAt(0)}
                          </Avatar>
                        ))}
                      </AvatarGroup>
                    </Box>
                  </Stack>
                </CardContent>
              </Card>
            </motion.div>
          </Grid>
        ))}
      </Grid>

      {/* Context Menu */}
      <Menu
        anchorEl={anchorEl}
        open={Boolean(anchorEl)}
        onClose={handleMenuClose}
        PaperProps={{
          sx: { borderRadius: 2, minWidth: 180 },
        }}
      >
        <MenuItem onClick={handleMenuClose}>
          <Visibility sx={{ mr: 1, fontSize: 20 }} />
          View Details
        </MenuItem>
        <MenuItem onClick={handleMenuClose}>
          <Download sx={{ mr: 1, fontSize: 20 }} />
          Download
        </MenuItem>
        <MenuItem onClick={handleMenuClose}>
          <Lock sx={{ mr: 1, fontSize: 20 }} />
          Manage Access
        </MenuItem>
        <MenuItem onClick={handleMenuClose} sx={{ color: 'error.main' }}>
          <Delete sx={{ mr: 1, fontSize: 20 }} />
          Delete
        </MenuItem>
      </Menu>
    </Box>
  );
}
