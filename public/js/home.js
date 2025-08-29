// Wait for the DOM to load

  // document.getElementById('lastfm_name_form').addEventListener('submit', async function(e) {
  //   e.preventDefault(); // Prevent form from refreshing the page

  //   const input = document.getElementById('userInput').value;

  //   console.log(`Input received from user: ${input} `)

  //   // Send POST request to backend
  //   const res = await fetch('/submit', {
  //     method: 'POST',
  //     headers: {
  //       'Content-Type': 'application/json',
  //     },
  //     body: JSON.stringify({ userInput: input }),
  //   });

  //   const result = await res.text();
  //   console.log(f`Server response: ${result}`);
  // });

document.addEventListener('DOMContentLoaded', function () {
    const form = document.getElementById('lastfm_name_form');
    if (form) {
      form.addEventListener('submit', async function (e) {
        e.preventDefault();

        const formData = new FormData(form);
        const username = formData.get("get_lastfm_username");

        const res = await fetch('/submit', {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
          },
          body: JSON.stringify({ userInput: username }),
        });

        const result = await res.text();
        console.log(`image recieved, at dir: ${result}`);

        if(result){
          const img = document.getElementById('img_chart');

          // Set its attributes
          img.src = result;
          //img.alt = altText;
        }

      });
    } else {
      console.error('Form not found in the DOM');
    }
  });

// document.addEventListener("DOMContentLoaded", () => {
//   const form = document.getElementById("lastfm_name_form");
//   if(form){
//     form.add
//   }

//   form.addEventListener("submit", (event) => {
//     event.preventDefault(); // Stop form from refreshing the page

//     const formData = new FormData(form);
//     const username = formData.get("get_lastfm_username");

//     console.log("Form submitted with username:", username);

//     //submit fetch request to server
//     // const res = await fetch('/submit', {
//     //   method: 'POST',
//     //   headers: {
//     //     'Content-Type': 'application/json',
//     //   },
//     //   body: JSON.stringify({ userInput: input }),
//     // });

//     // const spawner = require('child_process').spawn

//     // // console.log('Data sent to python script:', data_to_pass_in);
//     // const python_process = spawner('python', ['LastFMUser.py', username]);

//     // var image_file_name = ""

//     // //send request to python script for img file name 
//     // python_process.stdout.on('data', data => {
//     //   image_file_name = data.toString().trim();
//     //   console.log(image_file_name);
//     // });

    

//   });
// });
