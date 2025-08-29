//create app with express
const express = require('express')
const app = express()

app.set('view engine','ejs')

app.use(express.json())

//static files 
app.use(express.static('public'))
app.use('/css',express.static(__dirname+'public/css'))
app.use('/js',express.static(__dirname+'public/js'))
app.use('/img',express.static(__dirname+'public/img'))

//get request example, we have a request and response var 

app.get("/",(req,res) =>{
    // res.status(500).send("hi")
    // res.send("Hi")

    //we can also send stuff to user to download
    // res.download("server.js")

    //we can also render an html file 

    res.render('index')
})

app.post('/submit',(req,res) => {
    const { userInput } = req.body;

    console.log(`Received in server: ${userInput}`)

    const spawner = require('child_process').spawn

    console.log('Data sent to python script:', userInput);
    const python_process = spawner('python', ['LastFMUser.py', userInput]);

    var image_file_name = ""

    //send request to python script for img file name 
    python_process.stdout.on('data', data => {
      image_file_name = data.toString().trim();
      console.log(image_file_name);
      res.send(image_file_name)
    });
} )



//pass in port 
const port = 3000
app.listen(port,() => console.info(`Listening on port ${port}`))
