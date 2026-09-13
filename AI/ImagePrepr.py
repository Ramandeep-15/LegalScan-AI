import cv2
import numpy as np


class ImagePreprocessor:

    def __init__(self):
        pass

    def resize_image(self, image, width=1600):
        height, current_width = image.shape[:2]

        if current_width == width:
            return image

        ratio = width / current_width
        new_height = int(height * ratio)

        return cv2.resize(
            image,
            (width, new_height),
            interpolation=cv2.INTER_AREA
        )

    def denoise(self, image):
        return cv2.fastNlMeansDenoisingColored(
            image,
            None,
            10,
            10,
            7,
            21
        )

    def enhance_contrast(self, image):
        lab = cv2.cvtColor(image, cv2.COLOR_BGR2LAB)

        l, a, b = cv2.split(lab)

        clahe = cv2.createCLAHE(
            clipLimit=2.0,
            tileGridSize=(8, 8)
        )

        l = clahe.apply(l)

        enhanced = cv2.merge((l, a, b))

        return cv2.cvtColor(
            enhanced,
            cv2.COLOR_LAB2BGR
        )

    def deskew(self, image):
        gray = cv2.cvtColor(
            image,
            cv2.COLOR_BGR2GRAY
        )

        _, threshold = cv2.threshold(
            gray,
            0,
            255,
            cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU
        )

        coords = np.column_stack(
            np.where(threshold > 0)
        )

        if len(coords) < 10:
            return image

        angle = cv2.minAreaRect(coords)[-1]

        if angle < -45:
            angle = -(90 + angle)
        else:
            angle = -angle

        if abs(angle) > 10:
            return image

        height, width = image.shape[:2]

        center = (
            width // 2,
            height // 2
        )

        matrix = cv2.getRotationMatrix2D(
            center,
            angle,
            1.0
        )

        return cv2.warpAffine(
            image,
            matrix,
            (width, height),
            flags=cv2.INTER_CUBIC,
            borderMode=cv2.BORDER_REPLICATE
        )

    def cylindrical_unwarp(
        self,
        image,
        focal_length=None
    ):
        height, width = image.shape[:2]

        if focal_length is None:
            focal_length = width

        center_x = width / 2.0
        center_y = height / 2.0

        x, y = np.meshgrid(
            np.arange(width),
            np.arange(height)
        )

        theta = (
            x - center_x
        ) / focal_length

        source_x = (
            focal_length * np.tan(theta)
            + center_x
        )

        source_y = (
            (y - center_y)
            / np.cos(theta)
            + center_y
        )

        map_x = source_x.astype(
            np.float32
        )

        map_y = source_y.astype(
            np.float32
        )

        return cv2.remap(
            image,
            map_x,
            map_y,
            interpolation=cv2.INTER_LINEAR,
            borderMode=cv2.BORDER_REPLICATE
        )

    def preprocess(
        self,
        image_path,
        output_path=None
    ):
        image = cv2.imread(
            image_path
        )

        if image is None:
            raise ValueError(
                "Could not read the image."
            )

        image = self.resize_image(
            image
        )

        image = self.denoise(
            image
        )

        image = self.enhance_contrast(
            image
        )

        image = self.deskew(
            image
        )

        image = self.cylindrical_unwarp(
            image
        )

        if output_path:
            cv2.imwrite(
                output_path,
                image
            )

        return image


if __name__ == "__main__":

    processor = ImagePreprocessor()

    input_image = "test images/IMG3.jpeg"
    output_image = "processed_product.jpeg"

    processed_image = processor.preprocess(
        input_image,
        output_image
    )

    print(
        "Image preprocessing completed."
    )

    print(
        "Saved:",
        output_image
    )