import { useState, useMemo } from 'react';
import {
  ThemeProvider,
  CssBaseline,
  Box,
  AppBar,
  Toolbar,
  Typography,
  IconButton,
  Drawer,
  List,
  ListItem,
  ListItemButton,
  ListItemIcon,
  ListItemText,
  useMediaQuery,
  Avatar,
  Stack,
  Divider,
  Tooltip,
} from '@mui/material';
import {
  Menu as MenuIcon,
  Dashboard as DashboardIcon,
  Warning,
  Description,
  Security,
  Science,
  Visibility,
  Folder,
  Analytics,
  Settings as SettingsIcon,
  Brightness4,
  Brightness7,
  Logout,
} from '@mui/icons-material';
import { getTheme } from './theme';
import { motion, AnimatePresence } from 'motion/react';

// Import screens
import Login from './screens/Login';
import Dashboard from './screens/Dashboard';
import Incidents from './screens/Incidents';
import CompletionLog from './screens/CompletionLog';
import PolicyEditor from './screens/PolicyEditor';
import TestLab from './screens/TestLab';
// import ShadowAI from './screens/ShadowAI'; // Temporarily disabled - requires @mui/lab
import RAGVault from './screens/RAGVault';
import Observability from './screens/Observability';
import Settings from './screens/Settings';

const drawerWidth = 280;

const menuItems = [
  { id: 'dashboard', label: 'Dashboard', icon: <DashboardIcon />, component: Dashboard },
  { id: 'incidents', label: 'Security Incidents', icon: <Warning />, component: Incidents },
  { id: 'completion-log', label: 'Completion Log', icon: <Description />, component: CompletionLog },
  { id: 'policy-editor', label: 'Policy Editor', icon: <Security />, component: PolicyEditor },
  { id: 'test-lab', label: 'Test Lab', icon: <Science />, component: TestLab },
  // { id: 'shadow-ai', label: 'Shadow AI Detection', icon: <Visibility />, component: ShadowAI }, // Temporarily disabled
  { id: 'rag-vault', label: 'RAG Vault', icon: <Folder />, component: RAGVault },
  { id: 'observability', label: 'Observability', icon: <Analytics />, component: Observability },
  { id: 'settings', label: 'Settings', icon: <SettingsIcon />, component: Settings },
];

export default function App() {
  const [isAuthenticated, setIsAuthenticated] = useState(false);
  const [mode, setMode] = useState<'light' | 'dark'>('light');
  const [mobileOpen, setMobileOpen] = useState(false);
  const [activeScreen, setActiveScreen] = useState('dashboard');

  const isMobile = useMediaQuery('(max-width:900px)');
  const theme = useMemo(() => getTheme(mode), [mode]);

  const handleDrawerToggle = () => {
    setMobileOpen(!mobileOpen);
  };

  const handleScreenChange = (screenId: string) => {
    setActiveScreen(screenId);
    if (isMobile) {
      setMobileOpen(false);
    }
  };

  const handleThemeToggle = () => {
    setMode((prevMode) => (prevMode === 'light' ? 'dark' : 'light'));
  };

  const handleLogout = () => {
    setIsAuthenticated(false);
    setActiveScreen('dashboard');
  };

  const ActiveComponent = menuItems.find((item) => item.id === activeScreen)?.component || Dashboard;

  const drawer = (
    <Box sx={{ height: '100%', display: 'flex', flexDirection: 'column' }}>
      {/* Logo */}
      <Box sx={{ p: 3 }}>
        <Stack direction="row" spacing={2} alignItems="center">
          <Box
            sx={{
              width: 48,
              height: 48,
              borderRadius: '12px',
              background: (theme) =>
                `linear- gradient(135deg, ${theme.palette.primary.main} 0 %, ${theme.palette.primary.dark} 100 %)`,
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
            }}
          >
            <Security sx={{ color: 'white', fontSize: 28 }} />
          </Box>
          <Box>
            <Typography variant="subtitle1" sx={{ fontWeight: 700 }}>
              AI Sentinel
            </Typography>
            <Typography variant="caption" color="text.secondary">
              Security Platform
            </Typography>
          </Box>
        </Stack>
      </Box>

      <Divider />

      {/* Navigation */}
      <List sx={{ flex: 1, px: 2, py: 2 }}>
        {menuItems.map((item) => (
          <motion.div
            key={item.id}
            whileHover={{ x: 4 }}
            transition={{ duration: 0.2 }}
          >
            <ListItem disablePadding sx={{ mb: 0.5 }}>
              <ListItemButton
                selected={activeScreen === item.id}
                onClick={() => handleScreenChange(item.id)}
                sx={{
                  borderRadius: 2,
                  '&.Mui-selected': {
                    bgcolor: (theme) => `${theme.palette.primary.main}20`,
                    '&:hover': {
                      bgcolor: (theme) => `${theme.palette.primary.main}30`,
                    },
                  },
                  '&:hover': {
                    bgcolor: (theme) =>
                      theme.palette.mode === 'light' ? 'grey.100' : 'grey.800',
                  },
                }}
              >
                <ListItemIcon
                  sx={{
                    color: activeScreen === item.id ? 'primary.main' : 'text.secondary',
                    minWidth: 40,
                  }}
                >
                  {item.icon}
                </ListItemIcon>
                <ListItemText
                  primary={item.label}
                  primaryTypographyProps={{
                    variant: 'bodyMedium',
                    fontWeight: activeScreen === item.id ? 600 : 400,
                  }}
                />
              </ListItemButton>
            </ListItem>
          </motion.div>
        ))}
      </List>

      <Divider />

      {/* User Profile */}
      <Box sx={{ p: 2 }}>
        <Stack direction="row" spacing={2} alignItems="center">
          <Avatar sx={{ bgcolor: 'primary.main' }}>AD</Avatar>
          <Box sx={{ flex: 1 }}>
            <Typography variant="body2" sx={{ fontWeight: 600 }}>
              Admin User
            </Typography>
            <Typography variant="caption" color="text.secondary">
              admin@company.com
            </Typography>
          </Box>
          <Tooltip title="Logout">
            <IconButton size="small" onClick={handleLogout}>
              <Logout />
            </IconButton>
          </Tooltip>
        </Stack>
      </Box>
    </Box>
  );

  if (!isAuthenticated) {
    return (
      <ThemeProvider theme={theme}>
        <CssBaseline />
        <Login onLogin={() => setIsAuthenticated(true)} />
      </ThemeProvider>
    );
  }

  return (
    <ThemeProvider theme={theme}>
      <CssBaseline />
      <Box sx={{ display: 'flex', minHeight: '100vh' }}>
        {/* App Bar */}
        <AppBar
          position="fixed"
          elevation={0}
          sx={{
            width: { md: `calc(100 % - ${drawerWidth}px)` },
            ml: { md: `${drawerWidth}px` },
            bgcolor: 'background.paper',
            borderBottom: 1,
            borderColor: 'divider',
          }}
        >
          <Toolbar>
            <IconButton
              color="inherit"
              edge="start"
              onClick={handleDrawerToggle}
              sx={{ mr: 2, display: { md: 'none' } }}
            >
              <MenuIcon />
            </IconButton>
            <Typography variant="subtitle1" color="text.primary" sx={{ flex: 1 }}>
              {menuItems.find((item) => item.id === activeScreen)?.label}
            </Typography>
            <Tooltip title={`Switch to ${mode === 'light' ? 'dark' : 'light'} mode`}>
              <IconButton onClick={handleThemeToggle} color="inherit">
                {mode === 'dark' ? <Brightness7 /> : <Brightness4 />}
              </IconButton>
            </Tooltip>
          </Toolbar>
        </AppBar>

        {/* Drawer */}
        <Box
          component="nav"
          sx={{ width: { md: drawerWidth }, flexShrink: { md: 0 } }}
        >
          {/* Mobile drawer */}
          <Drawer
            variant="temporary"
            open={mobileOpen}
            onClose={handleDrawerToggle}
            ModalProps={{
              keepMounted: true, // Better mobile performance
            }}
            sx={{
              display: { xs: 'block', md: 'none' },
              '& .MuiDrawer-paper': {
                boxSizing: 'border-box',
                width: drawerWidth,
              },
            }}
          >
            {drawer}
          </Drawer>
          {/* Desktop drawer */}
          <Drawer
            variant="permanent"
            sx={{
              display: { xs: 'none', md: 'block' },
              '& .MuiDrawer-paper': {
                boxSizing: 'border-box',
                width: drawerWidth,
                borderRight: 1,
                borderColor: 'divider',
              },
            }}
            open
          >
            {drawer}
          </Drawer>
        </Box>

        {/* Main content */}
        <Box
          component="main"
          sx={{
            flexGrow: 1,
            p: 3,
            width: { md: `calc(100 % - ${drawerWidth}px)` },
            mt: 8,
          }}
        >
          <AnimatePresence mode="wait">
            <motion.div
              key={activeScreen}
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: -20 }}
              transition={{ duration: 0.3, ease: [0.4, 0, 0.2, 1] }}
            >
              <ActiveComponent />
            </motion.div>
          </AnimatePresence>
        </Box>
      </Box>
    </ThemeProvider>
  );
}
