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
