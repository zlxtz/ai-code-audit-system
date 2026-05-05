public class OrderController {
    public void export(String fileName) throws Exception {
        Runtime.getRuntime().exec("cat " + fileName);
    }
}
