// From the project root: npx tailwindcss@3.4.17 --config quiz/tailwind.config.cjs --input quiz/tailwind.input.css --output quiz/quiz-compiled.css --minify
module.exports = {
      content: ["./quiz/index.html"],
      theme: {
        extend: {
          colors: {
            linen: '#FBF9F5',
            terracotta: '#C86D51',
            terracottaDark: '#A85238',
            olive: '#5A6855',
            sand: '#F2ECE4',
            charcoal: '#2D2825',
            warmGray: '#7A726C',
            cream: '#FFFDF9'
          },
          fontFamily: {
            serif: ['"Cormorant Garamond"', 'serif'],
            sans: ['"Plus Jakarta Sans"', 'sans-serif']
          }
        }
      }
    };
