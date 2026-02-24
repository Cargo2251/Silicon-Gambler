import pygame

class Button():
    def __init__(self, pos, image_path, hover_image_path=None, scale=1.0):
        self.pos = pos
        
        # Load base image
        self.base_image = pygame.image.load(image_path)
        if scale != 1.0:
            width = int(self.base_image.get_width() * scale)
            height = int(self.base_image.get_height() * scale)
            self.base_image = pygame.transform.scale(self.base_image, (width, height))
        
        # Load hover image or use base image
        if hover_image_path:
            self.hover_image = pygame.image.load(hover_image_path)
            if scale != 1.0:
                self.hover_image = pygame.transform.scale(self.hover_image, (width, height))
        else:
            self.hover_image = self.base_image
            
        self.image = self.base_image
        self.rect = self.image.get_rect(center=self.pos)

    def update(self, screen):
        screen.blit(self.image, self.rect)

    def checkForAction(self, position):
        return self.rect.collidepoint(position)
    
    def colorChange(self, position):
        if self.rect.collidepoint(position):
            self.image = self.hover_image
        else:
            self.image = self.base_image