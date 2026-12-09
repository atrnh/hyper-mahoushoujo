const themes = {
  // The original light theme.
  light: {
    foregroundColor: '#453d40',
    backgroundColor: '#ffffff',
    cursorColor: '#abc8ff',
    colors: {
      black: '#abc8ff',
      lightBlack: '#a1a2fb',
      red: '#ff98c5',
      lightRed: '#ff71b5',
      green: '#54d7d0',
      lightGreen: '#27b2ca',
      yellow: '#fcd198',
      lightYellow: '#fca760',
      blue: '#93e0ff',
      lightBlue: '#6693b3',
      magenta: '#9999db',
      lightMagenta: '#7d69d2',
      cyan: '#c9acca',
      lightCyan: '#d56fa9',
      white: '#807dc3',
      lightWhite: '#3a3690'
    }
  },

  // Warm pink paper background. The original hues, deepened for readability:
  // normal colors are at least 3:1 and bright colors at least 4.5:1.
  'sakura-morning': {
    foregroundColor: '#4a3540',
    backgroundColor: '#fff4f8',
    cursorColor: '#ff71b5',
    colors: {
      black: '#f2d4e2',
      lightBlack: '#a0889a',
      red: '#e0559a',
      lightRed: '#c2307a',
      green: '#1a9e96',
      lightGreen: '#0b7680',
      yellow: '#b47a1c',
      lightYellow: '#975a10',
      blue: '#3a92c4',
      lightBlue: '#2b6a96',
      magenta: '#8a6fd0',
      lightMagenta: '#6a4cc0',
      cyan: '#b0679e',
      lightCyan: '#a63d80',
      white: '#7a7090',
      lightWhite: '#3d3550'
    }
  },

  // Pale lavender background with a deep indigo foreground. Same contrast
  // targets as sakura-morning, leaning toward blue and violet.
  'lavender-dream': {
    foregroundColor: '#2f2a55',
    backgroundColor: '#f5f2ff',
    cursorColor: '#9999db',
    colors: {
      black: '#ddd8f7',
      lightBlack: '#8984ae',
      red: '#e05a8e',
      lightRed: '#c23a72',
      green: '#2a9d8f',
      lightGreen: '#167873',
      yellow: '#b07a1a',
      lightYellow: '#935a12',
      blue: '#4a86d0',
      lightBlue: '#2e62a8',
      magenta: '#8466e0',
      lightMagenta: '#6446c8',
      cyan: '#a46cc0',
      lightCyan: '#8a4aa8',
      white: '#6f6a99',
      lightWhite: '#2f2a55'
    }
  },

  // Deep plum background. The light theme's normal and bright colors trade
  // places: saturated colors for everyday text, pastels for bright.
  'midnight-plum': {
    foregroundColor: '#eadff0',
    backgroundColor: '#241b2f',
    cursorColor: '#ff98c5',
    colors: {
      black: '#3a2f4a',
      lightBlack: '#7a6d94',
      red: '#ff71b5',
      lightRed: '#ff98c5',
      green: '#27b2ca',
      lightGreen: '#54d7d0',
      yellow: '#fca760',
      lightYellow: '#fcd198',
      blue: '#6693b3',
      lightBlue: '#93e0ff',
      magenta: '#9999db',
      lightMagenta: '#c4b5ff',
      cyan: '#d56fa9',
      lightCyan: '#c9acca',
      white: '#c9c3e6',
      lightWhite: '#ffffff'
    }
  },

  // Deep indigo background. Keeps the light theme's pastels as the normal
  // colors and adds lighter pastels for bright.
  'starlit-indigo': {
    foregroundColor: '#e6e4ff',
    backgroundColor: '#1c1b3a',
    cursorColor: '#abc8ff',
    colors: {
      black: '#2e2c5c',
      lightBlack: '#6b6aa8',
      red: '#ff98c5',
      lightRed: '#ffb8d8',
      green: '#54d7d0',
      lightGreen: '#8beee6',
      yellow: '#fcd198',
      lightYellow: '#ffe6c2',
      blue: '#93e0ff',
      lightBlue: '#c2eeff',
      magenta: '#9999db',
      lightMagenta: '#bdb8f5',
      cyan: '#c9acca',
      lightCyan: '#f0a6cf',
      white: '#c4c2ee',
      lightWhite: '#ffffff'
    }
  },

  // Near-black background with saturated, glowing colors.
  'neon-transformation': {
    foregroundColor: '#fbeef4',
    backgroundColor: '#141016',
    cursorColor: '#ff71b5',
    colors: {
      black: '#2a2230',
      lightBlack: '#6f5f78',
      red: '#ff5fa8',
      lightRed: '#ff8cc6',
      green: '#2fe0d2',
      lightGreen: '#7ff5ec',
      yellow: '#ffb057',
      lightYellow: '#ffd59a',
      blue: '#4fc8ff',
      lightBlue: '#93e0ff',
      magenta: '#9f8cff',
      lightMagenta: '#c2b6ff',
      cyan: '#e078c0',
      lightCyan: '#f4a8dc',
      white: '#d8cfe0',
      lightWhite: '#ffffff'
    }
  }
};

exports.decorateConfig = config => {
  const variant = (config.mahoushoujo && config.mahoushoujo.variant) || 'light';
  const theme = themes[variant] || themes.light;
  return Object.assign({}, config, theme);
};
