package vn.backendlab.kafka;

import static org.assertj.core.api.Assertions.assertThat;

import org.junit.jupiter.api.Test;

class PartyTest {
    @Test
    void orderCarriesKeyValueAndHeader() {
        var record = Party.order("don", 7);
        assertThat(record.key()).isEqualTo("DT-007");
        assertThat(record.value()).isEqualTo("{\"mon\":\"Bánh mì\",\"ban\":20}");
        assertThat(new String(record.headers().lastHeader("nguon").value())).isEqualTo("app");
    }
}
