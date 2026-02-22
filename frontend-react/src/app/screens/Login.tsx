import { useState } from 'react';
import {
  Box,
  Button,
  Card,
  CardContent,
  TextField,
  Typography,
  ToggleButtonGroup,
  ToggleButton,
  InputAdornment,
  IconButton,
  Stack,
  Fade,
} from '@mui/material';
import { Visibility, VisibilityOff, Security, VpnKey, Login as LoginIcon } from '@mui/icons-material';
import { motion } from 'motion/react';

interface LoginProps {
  onLogin: () => void;
}

export default function Login({ onLogin }: LoginProps) {
  const [authMode, setAuthMode] = useState<'oauth' | 'apikey'>('oauth');
  const [showPassword, setShowPassword] = useState(false);
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [apiKey, setApiKey] = useState('');
  const [isLoading, setIsLoading] = useState(false);

  const handleLogin = () => {
    setIsLoading(true);
    setTimeout(() => {
      setIsLoading(false);
      onLogin();
    }, 1200);
  };

  return (
    <Box
      sx={{
        minHeight: '100vh',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        background: (theme) =>
          theme.palette.mode === 'light'
            ? 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)'
            : 'linear-gradient(135deg, #1a1a2e 0%, #16213e 100%)',
        padding: 3,
      }}
    >
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.5, ease: [0.4, 0, 0.2, 1] }}
      >
        <Card
          sx={{
            maxWidth: 450,
            width: '100%',
            boxShadow: 5,
          }}
        >
          <CardContent sx={{ p: 4 }}>
            <Stack spacing={3} alignItems="center">
              <motion.div
                initial={{ scale: 0 }}
                animate={{ scale: 1 }}
                transition={{ delay: 0.2, type: 'spring', stiffness: 200 }}
              >
                <Box
                  sx={{
                    width: 80,
                    height: 80,
                    borderRadius: '20px',
                    background: (theme) =>
                      `linear-gradient(135deg, ${theme.palette.primary.main} 0%, ${theme.palette.primary.dark} 100%)`,
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center',
                    mb: 2,
                  }}
                >
                  <Security sx={{ fontSize: 40, color: 'white' }} />
                </Box>
              </motion.div>

              <Typography variant="h4" sx={{ fontWeight: 600 }}>
                AI Sentinel
              </Typography>

              <Typography variant="body2" color="text.secondary" align="center">
                Secure LLM Gateway & Auditing Platform
              </Typography>

              <ToggleButtonGroup
                value={authMode}
                exclusive
                onChange={(_, value) => value && setAuthMode(value)}
                fullWidth
                sx={{ mt: 2 }}
              >
                <ToggleButton value="oauth">
                  <LoginIcon sx={{ mr: 1, fontSize: 20 }} />
                  OAuth2
                </ToggleButton>
                <ToggleButton value="apikey">
                  <VpnKey sx={{ mr: 1, fontSize: 20 }} />
                  API Key
                </ToggleButton>
              </ToggleButtonGroup>

              <Fade in={authMode === 'oauth'} unmountOnExit>
                <Box sx={{ width: '100%' }}>
                  <Stack spacing={2.5}>
                    <TextField
                      label="Email"
                      type="email"
                      fullWidth
                      value={email}
                      onChange={(e) => setEmail(e.target.value)}
                      variant="outlined"
                    />
                    <TextField
                      label="Password"
                      type={showPassword ? 'text' : 'password'}
                      fullWidth
                      value={password}
                      onChange={(e) => setPassword(e.target.value)}
                      variant="outlined"
                      InputProps={{
                        endAdornment: (
                          <InputAdornment position="end">
                            <IconButton onClick={() => setShowPassword(!showPassword)} edge="end">
                              {showPassword ? <VisibilityOff /> : <Visibility />}
                            </IconButton>
                          </InputAdornment>
                        ),
                      }}
                    />
                  </Stack>
                </Box>
              </Fade>

              <Fade in={authMode === 'apikey'} unmountOnExit>
                <Box sx={{ width: '100%' }}>
                  <TextField
                    label="API Key"
                    type={showPassword ? 'text' : 'password'}
                    fullWidth
                    value={apiKey}
                    onChange={(e) => setApiKey(e.target.value)}
                    variant="outlined"
                    placeholder="sk-..."
                    InputProps={{
                      endAdornment: (
                        <InputAdornment position="end">
                          <IconButton onClick={() => setShowPassword(!showPassword)} edge="end">
                            {showPassword ? <VisibilityOff /> : <Visibility />}
                          </IconButton>
                        </InputAdornment>
                      ),
                    }}
                  />
                </Box>
              </Fade>

              <Button
                variant="contained"
                fullWidth
                size="large"
                onClick={handleLogin}
                disabled={isLoading}
                sx={{
                  mt: 2,
                  py: 1.5,
                  fontSize: '16px',
                }}
              >
                {isLoading ? 'Authenticating...' : 'Sign In'}
              </Button>

              <Typography variant="caption" color="text.secondary">
                Protected by end-to-end encryption
              </Typography>
            </Stack>
          </CardContent>
        </Card>
      </motion.div>
    </Box>
  );
}
