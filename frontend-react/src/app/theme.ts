import { createTheme, ThemeOptions } from '@mui/material/styles';

// Material Design 3 Tonal Palettes
// Generated using M3 color system principles
const tonalPalettes = {
  // Primary - Purple/Violet (Brand Color)
  primary: {
    0: '#000000',
    10: '#21005D',
    20: '#381E72',
    30: '#4F378B',
    40: '#6750A4',
    50: '#7F67BE',
    60: '#9A82DB',
    70: '#B69DF8',
    80: '#D0BCFF',
    90: '#EADDFF',
    95: '#F6EDFF',
    99: '#FFFBFE',
    100: '#FFFFFF',
  },
  // Secondary - Muted Purple
  secondary: {
    0: '#000000',
    10: '#1D192B',
    20: '#332D41',
    30: '#4A4458',
    40: '#625B71',
    50: '#7A7289',
    60: '#958DA5',
    70: '#B0A7C0',
    80: '#CCC2DC',
    90: '#E8DEF8',
    95: '#F6EDFF',
    99: '#FFFBFE',
    100: '#FFFFFF',
  },
  // Tertiary - Pink/Rose
  tertiary: {
    0: '#000000',
    10: '#31111D',
    20: '#492532',
    30: '#633B48',
    40: '#7D5260',
    50: '#986977',
    60: '#B58392',
    70: '#D29DAC',
    80: '#EFB8C8',
    90: '#FFD8E4',
    95: '#FFECF1',
    99: '#FFFBFA',
    100: '#FFFFFF',
  },
  // Neutral - Grays
  neutral: {
    0: '#000000',
    10: '#1C1B1F',
    20: '#313033',
    30: '#484649',
    40: '#605D62',
    50: '#787579',
    60: '#939094',
    70: '#AEAAAE',
    80: '#C9C5CA',
    90: '#E6E1E5',
    95: '#F4EFF4',
    99: '#FFFBFE',
    100: '#FFFFFF',
  },
  // Neutral Variant - Warm Grays
  neutralVariant: {
    0: '#000000',
    10: '#1D1A22',
    20: '#322F37',
    30: '#49454F',
    40: '#605D66',
    50: '#79747E',
    60: '#938F99',
    70: '#AEA9B4',
    80: '#CAC4D0',
    90: '#E7E0EC',
    95: '#F5EFF7',
    99: '#FFFBFE',
    100: '#FFFFFF',
  },
  // Error - Red
  error: {
    0: '#000000',
    10: '#410E0B',
    20: '#601410',
    30: '#8C1D18',
    40: '#B3261E',
    50: '#DC362E',
    60: '#E46962',
    70: '#EC928E',
    80: '#F2B8B5',
    90: '#F9DEDC',
    95: '#FCEEEE',
    99: '#FFFBF9',
    100: '#FFFFFF',
  },
};

// M3 Typography Type Scale mapped to MUI variants
const typography = {
  fontFamily: '"Roboto", "Helvetica", "Arial", sans-serif',

  // Display styles (h1, h2, h3)
  h1: {
    fontFamily: '"Roboto", sans-serif',
    fontSize: '3.5625rem', // 57px - Display Large
    fontWeight: 400,
    lineHeight: 1.12,
    letterSpacing: '-0.25px',
  },
  h2: {
    fontFamily: '"Roboto", sans-serif',
    fontSize: '2.8125rem', // 45px - Display Medium
    fontWeight: 400,
    lineHeight: 1.16,
    letterSpacing: '0px',
  },
  h3: {
    fontFamily: '"Roboto", sans-serif',
    fontSize: '2.25rem', // 36px - Display Small
    fontWeight: 400,
    lineHeight: 1.22,
    letterSpacing: '0px',
  },

  // Headline styles (h4, h5, h6)
  h4: {
    fontFamily: '"Roboto", sans-serif',
    fontSize: '2rem', // 32px - Headline Large
    fontWeight: 400,
    lineHeight: 1.25,
    letterSpacing: '0px',
  },
  h5: {
    fontFamily: '"Roboto", sans-serif',
    fontSize: '1.75rem', // 28px - Headline Medium
    fontWeight: 400,
    lineHeight: 1.29,
    letterSpacing: '0px',
  },
  h6: {
    fontFamily: '"Roboto", sans-serif',
    fontSize: '1.5rem', // 24px - Headline Small
    fontWeight: 400,
    lineHeight: 1.33,
    letterSpacing: '0px',
  },

  // Title styles (subtitle1, subtitle2, button)
  subtitle1: {
    fontFamily: '"Roboto", sans-serif',
    fontSize: '1.375rem', // 22px - Title Large
    fontWeight: 500,
    lineHeight: 1.27,
    letterSpacing: '0px',
  },
  subtitle2: {
    fontFamily: '"Roboto", sans-serif',
    fontSize: '1rem', // 16px - Title Medium
    fontWeight: 500,
    lineHeight: 1.5,
    letterSpacing: '0.15px',
  },
  button: {
    fontFamily: '"Roboto", sans-serif',
    fontSize: '0.875rem', // 14px - Label Large
    fontWeight: 500,
    lineHeight: 1.43,
    letterSpacing: '0.1px',
    textTransform: 'none' as const,
  },

  // Body styles (body1, body2)
  body1: {
    fontFamily: '"Roboto", sans-serif',
    fontSize: '1rem', // 16px - Body Large
    fontWeight: 400,
    lineHeight: 1.5,
    letterSpacing: '0.5px',
  },
  body2: {
    fontFamily: '"Roboto", sans-serif',
    fontSize: '0.875rem', // 14px - Body Medium
    fontWeight: 400,
    lineHeight: 1.43,
    letterSpacing: '0.25px',
  },

  // Label styles (caption, overline)
  caption: {
    fontFamily: '"Roboto", sans-serif',
    fontSize: '0.75rem', // 12px - Body Small
    fontWeight: 400,
    lineHeight: 1.33,
    letterSpacing: '0.4px',
  },
  overline: {
    fontFamily: '"Roboto", sans-serif',
    fontSize: '0.6875rem', // 11px - Label Small
    fontWeight: 500,
    lineHeight: 1.45,
    letterSpacing: '0.5px',
    textTransform: 'uppercase' as const,
  },
};

// Create M3 theme
export const getTheme = (mode: 'light' | 'dark') => {
  const palette = mode === 'light' ? {
    mode: mode as 'light',
    primary: {
      main: tonalPalettes.primary[40],
      light: tonalPalettes.primary[80],
      dark: tonalPalettes.primary[20],
      contrastText: '#FFFFFF',
    },
    secondary: {
      main: tonalPalettes.secondary[40],
      light: tonalPalettes.secondary[80],
      dark: tonalPalettes.secondary[20],
      contrastText: '#FFFFFF',
    },
    tertiary: {
      main: tonalPalettes.tertiary[40],
      light: tonalPalettes.tertiary[80],
      dark: tonalPalettes.tertiary[20],
    },
    error: {
      main: tonalPalettes.error[40],
      light: tonalPalettes.error[80],
      dark: tonalPalettes.error[20],
      contrastText: '#FFFFFF',
    },
    warning: {
      main: '#F9A825',
      light: '#FDD835',
      dark: '#F57F17',
    },
    success: {
      main: '#2E7D32',
      light: '#4CAF50',
      dark: '#1B5E20',
    },
    background: {
      default: tonalPalettes.neutral[99],
      paper: tonalPalettes.neutral[100],
    },
    surface: {
      main: tonalPalettes.neutral[99],
      bright: tonalPalettes.neutral[100],
      dim: tonalPalettes.neutral[95],
      container: tonalPalettes.neutral[95],
      containerHigh: tonalPalettes.neutral[90],
      containerHighest: tonalPalettes.neutral[90],
    },
    text: {
      primary: tonalPalettes.neutral[10],
      secondary: tonalPalettes.neutral[30],
      disabled: tonalPalettes.neutral[50],
    },
    divider: tonalPalettes.neutralVariant[90],
  } : {
    mode: mode as 'dark',
    primary: {
      main: tonalPalettes.primary[80],
      light: tonalPalettes.primary[60],
      dark: tonalPalettes.primary[90],
      contrastText: tonalPalettes.primary[20],
    },
    secondary: {
      main: tonalPalettes.secondary[80],
      light: tonalPalettes.secondary[60],
      dark: tonalPalettes.secondary[90],
      contrastText: tonalPalettes.secondary[20],
    },
    tertiary: {
      main: tonalPalettes.tertiary[80],
      light: tonalPalettes.tertiary[60],
      dark: tonalPalettes.tertiary[90],
    },
    error: {
      main: tonalPalettes.error[80],
      light: tonalPalettes.error[60],
      dark: tonalPalettes.error[90],
      contrastText: tonalPalettes.error[20],
    },
    warning: {
      main: '#FDD835',
      light: '#FFEB3B',
      dark: '#F9A825',
    },
    success: {
      main: '#66BB6A',
      light: '#81C784',
      dark: '#4CAF50',
    },
    background: {
      default: tonalPalettes.neutral[10],
      paper: tonalPalettes.neutral[20],
    },
    surface: {
      main: tonalPalettes.neutral[10],
      bright: tonalPalettes.neutral[30],
      dim: tonalPalettes.neutral[10],
      container: tonalPalettes.neutral[20],
      containerHigh: tonalPalettes.neutral[30],
      containerHighest: tonalPalettes.neutral[40],
    },
    text: {
      primary: tonalPalettes.neutral[90],
      secondary: tonalPalettes.neutral[80],
      disabled: tonalPalettes.neutral[60],
    },
    divider: tonalPalettes.neutralVariant[30],
  };

  return createTheme({
    palette,
    typography,
    shape: {
      borderRadius: 12, // M3 uses larger, softer corners
    },
    spacing: 4, // 4px grid system
    components: {
      MuiButton: {
        styleOverrides: {
          root: {
            borderRadius: 20,
            padding: '10px 24px',
            textTransform: 'none',
            fontWeight: 500,
            fontSize: '0.875rem',
            boxShadow: 'none',
            '&:hover': {
              boxShadow: 'none',
            },
          },
          contained: {
            '&:hover': {
              boxShadow: '0px 1px 2px rgba(0, 0, 0, 0.3), 0px 2px 6px rgba(0, 0, 0, 0.15)',
            },
          },
        },
      },
      MuiCard: {
        styleOverrides: {
          root: {
            borderRadius: 12,
            boxShadow: mode === 'light'
              ? '0px 1px 2px rgba(0, 0, 0, 0.05), 0px 1px 3px rgba(0, 0, 0, 0.1)'
              : '0px 1px 3px rgba(0, 0, 0, 0.2), 0px 2px 6px rgba(0, 0, 0, 0.15)',
            backgroundImage: 'none',
            transition: 'box-shadow 0.3s cubic-bezier(0.4, 0, 0.2, 1)',
            '&:hover': {
              boxShadow: mode === 'light'
                ? '0px 2px 4px rgba(0, 0, 0, 0.1), 0px 4px 8px rgba(0, 0, 0, 0.1)'
                : '0px 4px 8px rgba(0, 0, 0, 0.3), 0px 6px 12px rgba(0, 0, 0, 0.2)',
            },
          },
        },
      },
      MuiChip: {
        styleOverrides: {
          root: {
            borderRadius: 8,
            fontWeight: 500,
            fontSize: '0.875rem',
          },
        },
      },
      MuiTextField: {
        styleOverrides: {
          root: {
            '& .MuiOutlinedInput-root': {
              borderRadius: 12,
              '& fieldset': {
                borderWidth: 1,
              },
              '&:hover fieldset': {
                borderWidth: 1,
              },
              '&.Mui-focused fieldset': {
                borderWidth: 2,
              },
            },
          },
        },
      },
      MuiPaper: {
        styleOverrides: {
          root: {
            backgroundImage: 'none',
          },
        },
      },
    },
    transitions: {
      duration: {
        shortest: 150,
        shorter: 200,
        short: 250,
        standard: 300,
        complex: 375,
        enteringScreen: 225,
        leavingScreen: 195,
      },
      easing: {
        easeInOut: 'cubic-bezier(0.4, 0, 0.2, 1)',
        easeOut: 'cubic-bezier(0.0, 0, 0.2, 1)',
        easeIn: 'cubic-bezier(0.4, 0, 1, 1)',
        sharp: 'cubic-bezier(0.4, 0, 0.6, 1)',
      },
    },
  } as ThemeOptions);
};

// TypeScript module augmentation for custom palette colors
declare module '@mui/material/styles' {
  interface Palette {
    tertiary: Palette['primary'];
    surface: {
      main: string;
      bright: string;
      dim: string;
      container: string;
      containerHigh: string;
      containerHighest: string;
    };
  }
  interface PaletteOptions {
    tertiary?: PaletteOptions['primary'];
    surface?: {
      main?: string;
      bright?: string;
      dim?: string;
      container?: string;
      containerHigh?: string;
      containerHighest?: string;
    };
  }
}
