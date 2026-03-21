const swiper = new Swiper('.banner-swiper', {
    slidesPerView: 2,
    spaceBetween: 5,

  pagination: {
    el: '.swiper-pagination',
    clickable: true,
  },

  navigation: {
    nextEl: '.swiper-button-next',
    prevEl: '.swiper-button-prev',
  },


});

const specialSwiper = new Swiper('.special-swiper', {
    slidesPerView: 4,     // Hiển thị 4 ảnh cùng lúc
    spaceBetween: 20,
  pagination: {
    el: '.swiper-pagination',
    clickable: true,
  },

  navigation: {
    nextEl: '.swiper-button-next',
    prevEl: '.swiper-button-prev',
  },

});

const fuSwiper = new Swiper('.fu-swiper',{
    slidesPerView:4,
    spaceBetween:10,


  navigation: {
    nextEl: '.swiper-button-next',
    prevEl: '.swiper-button-prev',
  },
})
const workshopSwiper = new Swiper('.workshop-swiper',{
    slidesPerView:4,
    spaceBetween:10,


  navigation: {
    nextEl: '.swiper-button-next',
    prevEl: '.swiper-button-prev',
  },
})
const concertSwiper = new Swiper('.concert-swiper',{
    slidesPerView:4,
    spaceBetween:10,


  navigation: {
    nextEl: '.swiper-button-next',
    prevEl: '.swiper-button-prev',
  },
})