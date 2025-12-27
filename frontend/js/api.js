export async function sendAudio(audioBlob) {
  try {
    const formData = new FormData();
    formData.append("audio", audioBlob);
    formData.append(
      "namuna",
      !document.getElementById("namunaToggle").checked
    );

    const res = await fetch("http://localhost:8000/talk", {
      method: "POST",
      body: formData
    });

    if (!res.ok) {
      throw new Error(`HTTP error! status: ${res.status}`);
    }

    const data = await res.json();
    console.log('Response data:', data);

    // Show response text
    const responseCard = document.getElementById('response-card');
    responseCard.textContent = data.text;
    responseCard.classList.add('show');

    // Play audio chunks sequentially
    if (data.audio) {
      console.log('Audio URLs string:', data.audio);
      const urls = data.audio.split(',');
      console.log('Audio URLs array:', urls);
      playAudioChunks(urls);
    } else {
      console.log('No audio URLs received');
    }

    // Display images
    const imagesDiv = document.getElementById('images');
    imagesDiv.innerHTML = '';
    if (data.images && data.images.length > 0) {
      data.images.forEach(url => {
        const img = document.createElement('img');
        img.src = url;
        img.loading = 'lazy';
        imagesDiv.appendChild(img);
      });
    }
  } catch (error) {
    console.error('Error sending audio:', error);
    alert('Error: ' + error.message);
  }
}

async function playAudioChunks(audioUrls) {
  const audioContext = new (window.AudioContext || window.webkitAudioContext)();
  
  // Resume context if suspended (required for autoplay policies)
  if (audioContext.state === 'suspended') {
    await audioContext.resume();
  }

  for (const url of audioUrls) {
    if (!url.trim()) continue;
    console.log('Playing audio:', url);
    try {
      const response = await fetch(`http://localhost:8000${url}`);
      const arrayBuffer = await response.arrayBuffer();
      const audioBuffer = await audioContext.decodeAudioData(arrayBuffer);
      
      const source = audioContext.createBufferSource();
      source.buffer = audioBuffer;
      source.connect(audioContext.destination);
      
      await new Promise((resolve) => {
        source.onended = () => {
          console.log('Audio ended:', url);
          resolve();
        };
        source.start();
      });
    } catch (error) {
      console.error('Error playing audio chunk:', url, error);
    }
  }
}
