let plant_category = document.getElementById('plant-category')
let plant_max_Height = document.getElementById('plant-maxHeight')
let plant_strength = document.getElementById('plant-strength')
let plant_name = document.getElementById('plant-name')
let birthplace = document.getElementById('birthplace')
let names = document.getElementById('names')
let description = document.getElementById('description');
let plant_img = document.getElementById('plant-img')
let light_explain = document.getElementById('light-explain')
let N_distance= document.getElementById('N-distance')
let S_distance = document.getElementById('S-distance')
let light_need = document.getElementById('light-percent-value')
let humidity_explain= document.getElementById('humidity-explain')
let watering_amount_value = document.getElementById('watering-amount-value')
let watering_time = document.getElementById('watering-time')
let humidity_percent = document.getElementById('humidity-percent')
let soil_explain = document.getElementById('soil-explain')
let soil_combine = document.getElementById('soil-combine')
let fertilizer_explain = document.getElementById('fertilizer-explain')
let fertilizing_time = document.getElementById('fertilizing-time')
let fertilizer_value = document.getElementById('fertilizing-value')
let fertilizer_need = document.getElementById('fertilizer-need')
let teach_video_summery_t = document.getElementById('teach-video-summery')
let followUs = document.getElementById('followUs-main-img')
let followUs_tel = document.getElementById('followUs-telegram')
let followUs_insta = document.getElementById('followUs-instagram')
let plant_details_li = document.querySelectorAll('.plant-important-details-li')
let OnOff_circle = document.getElementById('OnOff_circle')
let OnOff_background = document.getElementById('OnOff')

document.addEventListener("DOMContentLoaded",function(){

    fetch('/static/home.json')

    .then(resp => resp.json())
    .then(data =>{

        const urlParams = new URLSearchParams(window.location.search);
        const flowerID = parseInt(urlParams.get('flower_id'));

        const flower = data.find(item => item.id === flowerID);


        if(flower){

           // teach video summery circle list style
           let teach_video_summery_text = flower.teach_video_summery;
           let summery_text_split = teach_video_summery_text.split('.');
           for(var i = 0;i<(summery_text_split.length) - 1;i++){
            let line = document.createElement('li')
            line.textContent = summery_text_split[i]
            teach_video_summery_t.append(line);
           }
           //
           plant_category.textContent = flower.category;
           plant_max_Height.textContent = flower.max_height;
           plant_strength.textContent = flower.reproduction;
           plant_name.textContent = flower.name;
           birthplace.textContent = flower.birthplace;
           names.textContent = flower.names;
           plant_img.src = flower.img;
           light_explain.textContent = flower.light_explain;
           N_distance.textContent = flower.N_distance;
           S_distance.textContent = flower.S_distance;
           light_need.textContent = flower.light_need;
           humidity_explain.textContent = flower.humidity_explain;
           watering_amount_value.textContent = flower.watering_amount_value;
           watering_time.textContent = flower.watering_time;
           humidity_percent.textContent = flower.humidity_percent;
           soil_explain.textContent = flower.soil_explain;
           soil_combine.textContent = flower.soil_combine;
           fertilizer_explain.textContent = flower.fertilizer_explain;
           fertilizing_time.textContent = flower.fertilizing_time;
           fertilizer_value.textContent = flower.fertilizer_amount;
           fertilizer_need.textContent = flower.fertilizer_need;
        }else{
            alert("Not Found 404!")
        }
    })
    .catch(error => console.log("error",error))
})


let basic_state = true;
followUs.addEventListener('click',function(){

    if(basic_state){
        followUs.style.cssText = 'padding:1rem;background:#e4e4e4f0'
       followUs.src = "images/cancel-svgrepo-com.svg"
       followUs_insta.style.cssText = 'opacity:1;transform: translateX(-65px);'
       followUs_tel.style.cssText = 'opacity:1;transform: translate(-30px,-60px);'
        basic_state =false;
    }else{
        followUs.src = "images/3787425_telegram_logo_messanger_social_social media_icon.svg"
        followUs.style.cssText = 'width:60px;height:60px'
        followUs_insta.style.cssText = 'opacity:0;transform: translateX(0);'
       followUs_tel.style.cssText = 'opacity:0;transform: translate(0,0);'
         basic_state = true;
    }

})

let status = false;
OnOff_circle.addEventListener('click',function(){

        if(!status){
            OnOff_circle.style.cssText='transform: translateX(32px)rotateZ(180deg); background: #ecf7ff;';
            // OnOff_background.style.cssText='background: rgba(113, 189, 255, 0.153);';
            OnOff_circle.src ="images/icons8-winter-50.png";
            status = true;

        }
        else{
            OnOff_circle.style.cssText='transform: translateX(0);background:#f7f4e7';
            OnOff_circle.src ="images/icons8-sun-50.png";
            // OnOff_background.style.cssText='background:rgba(255, 251, 0, 0.15)';
              description.style.cssText = 'background:white;';
            status = false;
        }
    })



